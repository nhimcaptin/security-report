"""Local, read-only comparison of reported locations. Never emit source text."""
import hashlib
import json
from pathlib import Path
import re
import subprocess


def git(root, *args):
    return subprocess.check_output(['git', '-C', str(root), *args])


def inventory(root):
    """Read the worktree, including tracked edits and nonignored untracked files."""
    paths = git(root, 'ls-files', '-z', '--cached', '--others', '--exclude-standard')
    result = {}
    for raw in sorted(set(paths.split(b'\0')) - {b''}):
        name = raw.decode('utf8')
        p = root / name
        if p.name in ('package.json', 'package-lock.json'):
            continue
        if not p.resolve().is_relative_to(root) or p.is_symlink():
            result[name] = 'skipped-link'
        elif not p.is_file():
            result[name] = 'missing'
        else:
            h = hashlib.sha256()
            with p.open('rb') as stream:
                for buf in iter(lambda: stream.read(1048576), b''):
                    h.update(buf)
            result[name] = h.hexdigest()
    return result


def fingerprint(files):
    return hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()


def compact(s):
    return ''.join((s or '').split())


def import_report(doc):
    text = doc[0].get_text()
    match = re.search(r'\bCommit\s+([a-fA-F0-9]{7,40})\b',text,re.I)
    branch = re.search(r'\bBranch\s+([^\s|]+)',text,re.I)
    revision = match.group(1) if match else ''
    full = re.search(r'\b[0-9a-f]{40}\b',text)
    if full and full.group().startswith(revision):
        revision = full.group()
    rows = []
    counts = {'WT':0,'HIST':0}
    for page in doc:
        for table in page.find_tables().tables:
            cells = table.extract()
            if not cells:
                continue
            head = compact(cells[0][0])
            for row in cells[1:]:
                if head == 'XSSID' and len(row)==7:
                    key,path,num,severity = map(compact,row[:4])
                    kind = 'XSS'
                    origin = revision
                elif head == 'Project' and len(row)==8 and 'Gitleaks' in str(row[1]):
                    history = 'history' in str(row[1]).lower()
                    kind = 'HIST' if history else 'WT'
                    counts[kind] += 1
                    key = f'{kind}-{counts[kind]:02}'
                    path,num = map(compact,row[3:5])
                    origin = compact(row[5]) if history else revision
                    severity = 'UNRATED'
                else:
                    continue
                if not num.isdecimal() or int(num)<1:
                    raise ValueError('Review ambiguous PDF line number manually: '+key)
                rows.append(dict(id=key,path=path,line=int(num),kind=kind,origin=origin,severity=severity))
    return revision,branch.group(1) if branch else '',rows


def compare(root, revision, entries, files):
    """Only access tracked baseline files and locations supplied by the report."""
    if not entries:
        return {}
    if not re.fullmatch('[0-9a-fA-F]{7,40}',revision):
        raise ValueError('Verify original commit from the report before comparison')
    rev = git(root,'rev-parse','--verify',revision+'^{commit}').decode().strip()
    tree = {}
    for record in git(root,'ls-tree','-rz',rev).split(b'\0'):
        if record:
            meta,name = record.split(b'\t',1)
            mode,kind,oid = meta.split()
            if mode.startswith(b'100') and kind==b'blob':
                tree[name.decode()] = oid.decode()
    renamed = {}
    diff=git(root,'diff','--no-ext-diff','--no-textconv','--name-status','-z','--diff-filter=R','-M',rev,'HEAD').split(b'\0')
    for idx in range(0,len(diff)-2,3):
        renamed[diff[idx+1].decode()]=diff[idx+2].decode()
    results={}
    cache={}
    for row in entries:
        key,path,n=row['id'],row['path'],row['line']
        if key in results:
            raise ValueError('Duplicate baseline ID '+key)
        current=renamed.get(path,path)
        if row['kind']=='HIST':
            state='HISTORY ONLY: confirm rotation or disposition separately'
        elif path not in tree or current not in files or len(files[current])!=64:
            state='UNRESOLVED: file missing, renamed, excluded or unavailable'
        else:
            if path not in cache:
                before=git(root,'cat-file','blob',tree[path]).replace(b'\r\n',b'\n')
                after=(root/current).read_bytes().replace(b'\r\n',b'\n')
                cache[path]=(before==after,before.splitlines(),after.splitlines())
            same,old,new=cache[path]
            if not 0<n<=len(old) or not old[n-1].strip():
                state='UNRESOLVED: check original mapping'
            elif same:
                state='UNCHANGED: file and reported line match baseline'
            elif n<=len(new) and old[n-1]==new[n-1]:
                state='LINE UNCHANGED: surrounding file changed'
            else:
                matches=[j for j,line in enumerate(new,1) if line.strip()==old[n-1].strip()]
                state=(f'MOVED OR REFORMATTED: candidate line {matches[0]}' if len(matches)==1 else
                       'AMBIGUOUS: several matching lines' if matches else
                       'CHANGED: original line absent, verify remediation')
            if current!=path:
                state+='; renamed to '+current
        results[key]=state
    return results
