"""Snapshot and normalize supplied review evidence without running scanners."""
import argparse
import datetime
import hashlib
import json
from pathlib import Path
import re
import subprocess

LEVELS = ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'UNRATED']
SOURCES = ('working_tree', 'history', 'opengrep', 'xss', 'local_review')
EXCLUDED = ('package.json', 'package-lock.json')


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root)


def snapshot(root):
    if Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve() != root:
        raise ValueError('Use the repository root')
    head = git(root, 'rev-parse', 'HEAD').decode().strip()
    branch = git(root, 'branch', '--show-current').decode().strip() or 'DETACHED'
    status = git(root, 'status', '--porcelain=v1', '-z', '-uall', '--no-renames')
    digest = hashlib.sha256(status)
    for entry in sorted(status.split(b'\0')):
        if not entry:
            continue
        p = root / entry[3:].decode()
        if p.name.lower() not in EXCLUDED and p.is_file() and p.resolve() == p:
            digest.update(hashlib.sha256(p.read_bytes()).digest())
    return dict(head=head, branch=branch, dirty=bool(status), state=digest.hexdigest())


def initialize(root):
    snap = snapshot(root)
    return dict(project=root.name, branch=snap['branch'], snapshot=snap,
                date=datetime.date.today().isoformat(), subtitle='Commit '+snap['head'],
                scope='source', coverage=dict.fromkeys(SOURCES, 'missing'),
                findings=[], secrets=[], xss=[], local_review=[], packages=[])


def verify(data, root):
    snap = snapshot(root)
    if (data.get('project') != root.name or data.get('snapshot') != snap
            or data.get('branch') != snap['branch']):
        raise ValueError('Missing or stale snapshot. Start with evidence.py and collect fresh evidence.')
    return snap


def severity(value):
    name = str(value).strip().upper()
    return name if name in LEVELS else 'UNRATED'


def location(path, line):
    path = str(path).strip().replace(chr(92), '/').removeprefix('./')
    if (':' in path or any(x in ('', '.', '..') for x in path.split('/'))
            or not re.fullmatch('[1-9][0-9]*', str(line))):
        raise ValueError('Expected a relative file and positive line number')
    return path, int(line)


def normalize(data, root=None):
    data = dict(data)
    source_only = data.get('scope', 'source') == 'source'
    def excluded(path):
        return source_only and path.split('/')[-1].lower() in EXCLUDED

    secrets, xss, findings = {}, {}, {}
    revisions = {}
    def revision(value):
        text = str(value).strip().lower()
        if text.startswith('tracked / '):
            prefix = text.split('/')[-1].strip()
            if root and (len(prefix)<7 or not data['snapshot']['head'].startswith(prefix)):
                raise ValueError('Tracked evidence does not match HEAD')
            return 'Working tree'
        if text in ('working tree', 'working-tree', 'worktree', 'current', 'tracked'):
            return 'Working tree'
        if not re.fullmatch('[0-9a-f]{7,64}', text):
            raise ValueError('Use Working tree or an unambiguous Git commit for secret evidence')
        if root and text not in revisions:
            commit = git(root, 'rev-parse', '--verify', text+'^{commit}').decode().strip()
            git(root, 'merge-base', '--is-ancestor', commit, 'HEAD')
            revisions[text] = commit
        return revisions.get(text, text)

    def secret(rule, path, line, rev, fix):
        path, line = location(path, line)
        if excluded(path):
            return
        rev = revision(rev)
        rule = rule.strip().lower()
        key = (rev, path, line, rule)
        if not rule:
            raise ValueError('Missing rule ID')
        row = [data['project'], 'Gitleaks', rule, path, line, rev, '[REDACTED]', fix]
        secrets[key] = min(row, secrets.get(key, row))

    for _, _, rule, path, line, rev, _, fix in data.get('secrets', []):
        secret(rule, path, line, rev, fix)
    for row in data.get('findings', []):
        _, _, ref, level, cat, title, loc, tool, desc, fix = row
        if 'gitleaks' in tool.lower():
            label = re.sub(r'working[ -]tree|git[ -]history', '', title.lower())
            rules = re.findall(r'\b[a-z0-9]+(?:-[a-z0-9]+)+\b', label)
            rule = rules[0] if len(rules)==1 else None
            if not rule:
                raise ValueError('Supply Gitleaks rule IDs in secrets rows')
            for part in loc.split('|'):
                m = re.fullmatch(r'(.+):([0-9]+)(?:\s+([a-fA-F0-9]{7,64}))?', part.strip())
                if not m or (not m[3] and not re.search(r'working[ -]tree|current', title, re.I)):
                    raise ValueError('Ambiguous Gitleaks location. Use structured secrets rows.')
                secret(rule, m[1], m[2], m[3] or 'Working tree', fix)
            continue
        if cat.strip().lower() in ('xss', 'cross-site scripting'):
            raise ValueError('Use xss rows only for XSS evidence. Omit aggregate cards.')
        if source_only and re.search(r'(?:^|[/\\\s|])package(?:-lock)?\.json(?:$|[:\s|])', loc, re.I):
            continue
        item = list(row)
        item[3] = severity(level)
        if ref in findings and findings[ref] != item:
            raise ValueError('Conflicting finding ID')
        findings[ref] = item
    for _, path, line, level, method, risk, fix in data.get('xss', []):
        path, line = location(path, line)
        if excluded(path):
            continue
        key = (path, line)
        item = (LEVELS.index(severity(level)), method, risk, fix)
        xss[key] = min(item, xss.get(key, item))
    data['xss'] = []
    for i, ((path, line), (rank, method, risk, fix)) in enumerate(sorted(xss.items()), 1):
        data['xss'].append([f'XSS-{i:03}', path, line, LEVELS[rank], method, risk, fix])
    data['secrets'] = [secrets[k] for k in sorted(secrets)]
    data['findings'] = [findings[k] for k in sorted(findings)]
    return data


def counts(data, cards):
    current = sum(row[5]=='Working tree' for row in data['secrets'])
    return dict(working_tree=current, history=len(data['secrets'])-current,
                xss=len(data['xss']), findings=len(data['findings']),
                severity={level:sum(c['severity']==level for c in cards) for level in LEVELS},
                total=len(cards))


if __name__ == '__main__':
    cli = argparse.ArgumentParser()
    cli.add_argument('repo', type=Path)
    cli.add_argument('output', type=Path)
    args = cli.parse_args()
    data = initialize(args.repo.resolve())
    with args.output.open('x', encoding='utf8') as f:
        json.dump(data, f, indent=2)
