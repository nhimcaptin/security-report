"""Merge sanitized evidence and OCR comments using server-managed settings."""
import argparse
import json
from pathlib import Path
import re
import textwrap
import subprocess
import auto_ocr
import evidence
from evidence import LEVELS
from ocr_html import read, match

BASE=Path(__file__).resolve().parents[1]
SECRET=re.compile(r'(?i)-----BEGIN [\w ]*PRIVATE KEY|(?:api[\s_-]?key|password|secret(?:key)?|token|authorization)["\s\x27]*[:=]\s*["\x27]?[^\s]{6,}|\b(?:AKIA[A-Z0-9]{16}|gh[pousr]_\w{20,}|sk-[\w-]{16,}|Bearer\s+\S{10,})')
def clean(x):
    text=str(x or '').strip()
    return '[Redacted: verify locally]' if SECRET.search(text) else text

def comments(args):
    if args.session:
        if not args.repo or not re.fullmatch(r'[\w][\w.-]{0,160}',args.session):
            raise ValueError('Specify a local --repo and valid --session ID')
        exe=auto_ocr.executable()
        if not exe:
            raise ValueError('OCR is unavailable. Supply an approved comments JSON using --comments.')
        cmd=[exe,'session','comments',args.session,'--json']
        if Path(exe).suffix.lower() in ('.cmd','.bat'):
            cmd=['cmd.exe','/d','/c',exe,*cmd[1:]]
        proc=subprocess.run(cmd,cwd=args.repo,capture_output=True,timeout=120)
        if proc.returncode:
            raise ValueError('Could not read the selected local OCR session')
        return json.loads(proc.stdout)
    return json.loads(args.comments.read_text(encoding='utf-8-sig')) if args.comments else []

def combine(data,raw,include,imported):
    local=data.get("local_review",[])
    if not isinstance(local,list):raise ValueError("Expected local_review array")
    if not isinstance(raw,list):
        raise ValueError('Expected an array from ocr session comments --json')
    if data.get('scope','source')=='source' and data.get('packages'):
        raise ValueError('Packages excluded from source-only review')
    cards=[]
    def add(ref,level,cat,title,path,source,body,fix,before='',after=''):
        level=evidence.severity(level)
        row=dict(zip(['id','severity','category','title','location','source','body','fix','before','after'],
                     map(clean,[ref,level,cat,title,path,source,body,fix,before,after])))
        if after and not SECRET.search(before+chr(10)+after):
            row.update(before=textwrap.dedent(before),after=textwrap.dedent(after))
        cards.append(row)
    for _,_,ref,l,c,title,loc,tool,desc,fix in data.get('findings',[]):
        add(ref,l,c,title,loc,tool,desc,fix)
    for ref,path,n,l,method,risk,fix in data.get('xss',[]):
        add(ref,l,'XSS','HTML rendering review',f'{path}:{n}',method,risk,fix)
    for n,(_,method,rule,path,line,rev,_,fix) in enumerate(data.get('secrets',[]),1):
        add(f'S-{n:03}','UNRATED','Secrets',rule,f'{path}:{line}',method,'Redacted observation / '+str(rev),fix)
    for n,(_,tool,file,pkg,v,l,ids,fix,_,desc) in enumerate(data.get('packages',[]),1):
        add(f'P-{n:03}',l,'Dependencies',pkg+' '+v,file,tool,ids+' / '+desc,'Fixed releases: '+fix)
    seen=set()
    counts={'OpenCodeReview':0,'Local review':0}
    def order(c):
        return (c['path'].replace(chr(92),'/'), int(c['start_line']),
                LEVELS.index(evidence.severity(c.get('severity'))), json.dumps(c,sort_keys=True))
    reviews = [('OpenCodeReview',c) for c in sorted(raw,key=order)]
    reviews.extend(('Local review',c) for c in sorted(local,key=order))
    for source,c in reviews:
        path=c['path'].replace(chr(92),'/')
        if path.split('/')[-1].lower() in ('package.json','package-lock.json') and data.get('scope','source')=='source':continue
        if path.lower().endswith(('.scss','.less','.css')):continue
        if path.startswith('/') or ':' in path or '..' in path.split('/') or not path:
            raise ValueError('Expected repository-relative OCR file paths')
        start=int(c['start_line']);end=int(c.get('end_line') or start)
        if start<1 or end<start:raise ValueError('Invalid OCR line range')
        loc=f'{path}:{start}'+(f'-{end}' if end!=start else '')
        body=clean(c['content'])
        if not body:raise ValueError('OCR comment has no content')
        key=(source,loc,' '.join(body.split()))
        if key in seen:continue
        seen.add(key)
        counts[source]+=1
        ref=('OCR' if source=='OpenCodeReview' else 'QA')+f'-{counts[source]:03}'
        cat=clean(c.get('category') or 'other').capitalize()
        title=clean(c.get('title') or body.splitlines()[0][:95])
        old,new='',''
        if (include or source=='Local review') and not any(part.startswith('.env') for part in path.split('/')):
            pair=[c.get(k) or '' for k in ('existing_code','suggestion_code')]
            if pair[1] and not any(SECRET.search(v) for v in pair):
                old,new=pair
        fix='Review the proposed change and run the relevant regression tests.' if new else 'Review the comment with the file owner and verify the change with a regression test.'
        add(ref,c.get('severity'),cat,title,loc,source,body,clean(c.get('fix') or fix),old,new)
    note=(str(counts['OpenCodeReview'])+' OpenCodeReview comments.' if imported else 'No verified OpenCodeReview session.')+' '+str(counts['Local review'])+' local review comments.'
    cards.sort(key=lambda r:(0 if r['source']=='OpenCodeReview' else 1 if r['source']=='Local review' else 2, LEVELS.index(r['severity'])))
    return dict(project=data['project'],branch=data.get('branch'),date=data.get('date'),subtitle=data['subtitle'],
                actions=data.get('actions',[]),note=note,cards=cards)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument('input',type=Path)
    cli.add_argument('output',type=Path)
    group=cli.add_mutually_exclusive_group()
    group.add_argument('--offline',action='store_true')
    group.add_argument('--comments',type=Path)
    group.add_argument('--session')
    group.add_argument('--ocr-html',type=Path)
    cli.add_argument('--repo',type=Path)
    cli.add_argument('--approved-diffs',action='store_true')
    a=cli.parse_args()
    if a.approved_diffs and not (a.comments or a.ocr_html):
        cli.error('Diff display requires reviewed --comments or --ocr-html')
    data=json.loads(a.input.read_text(encoding='utf-8-sig'))
    name=data['project']
    if not re.fullmatch(r'[\w][\w. -]*',name):cli.error('Use a simple project folder name')
    live = bool(a.repo and not (a.offline or a.session or a.comments or a.ocr_html))
    root = a.repo.resolve() if a.repo else None
    if root:
        evidence.verify(data, root)
    data = evidence.normalize(data, root)
    if live:
        raw,status,verified=auto_ocr.run(a.repo.resolve(),SECRET)
    elif a.ocr_html:
        project,raw=read(a.ocr_html)
        if name!=project or not a.repo or a.repo.resolve().name!=name:
            cli.error('Export project does not match the selected repository. Do not merge.')
        for c in raw:
            if c['path'].split('/')[-1] in ('package.json','package-lock.json'):continue
            if match(c,a.repo.resolve())!='exact':
                cli.error('OCR excerpt mismatch. Use only independently verified comments via --comments.')
    else:
        raw=comments(a)
    if data.get('local_review'):
        if not a.repo or a.repo.resolve().name!=name:cli.error('Provide the matching --repo for local reviews')
        for c in data['local_review']:
            if match(c,a.repo.resolve())!='exact':cli.error('Local review location no longer matches current code')
    model=combine(data,raw,a.approved_diffs or (live and verified),bool(a.comments or a.session or a.ocr_html or (live and verified)))
    if live:
        model['note']=status+' '+model['note'].replace('No verified OpenCodeReview session. ','')
        print(status)
    if root:
        model['snapshot'] = data['snapshot']
        snap = model['snapshot']
        print('Snapshot:', snap['branch'], snap['head'], 'dirty' if snap['dirty'] else 'clean', snap['state'])
    coverage = data.get('coverage', {})
    for key in evidence.SOURCES:
        state = coverage.get(key,'missing')
        if state not in ('complete','partial','missing','failed','skipped'):
            cli.error('Invalid coverage status for '+key)
        print(key, state)
    print('Evidence counts:', json.dumps(evidence.counts(data, model['cards']),sort_keys=True))
    if root:
        evidence.verify(data, root)
    a.output.mkdir(parents=True,exist_ok=True)
    html=a.output/(name+'.html')
    if html.exists():raise FileExistsError('Use a fresh staging folder')
    template=(BASE/'assets/viewer.html').read_text(encoding='utf8')
    payload=json.dumps(model,ensure_ascii=True).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
    with html.open('x',encoding='utf8') as f:f.write(template.replace('__MODEL__',payload))
    print(html,len(model['cards']),'review entries',sep='\n')

if __name__=='__main__':main()
