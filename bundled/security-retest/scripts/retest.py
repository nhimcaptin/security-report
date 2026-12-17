"""Evidence-based QA report. No network or project code execution."""
import argparse
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import tempfile
from xml.sax.saxutils import escape

import pymupdf
from source_check import inventory, fingerprint, import_report, compare
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import LongTable, Paragraph, SimpleDocTemplate, Spacer

drive = Path('D:/')
default_dir = drive if os.name == 'nt' and drive.exists() and os.access(drive, os.W_OK) else Path.home() / 'Documents'
BASE = default_dir / 'PDF'
OUT = default_dir / 'PDF-TEST'
COLORS = dict(FIXED='#D6F3E6', PARTIAL='#FFF0BA', OPEN='#FFDBDB',
              REGRESSED='#FFBFC0', UNVERIFIED='#E5EBF4')


def require(ok, message):
    if not ok:
        raise ValueError(message)


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def snapshot(root):
    def git(*args):
        return subprocess.check_output(['git','-C',str(root),*args], text=True).strip()
    require(Path(git('rev-parse','--show-toplevel')).resolve() == root, 'Use repository root')
    return dict(project=root.name, root=str(root), branch=git('branch','--show-current') or 'DETACHED',
                commit=git('rev-parse','HEAD'), dirty=bool(git('status','--porcelain')))


def prepare(root, src, baseline):
    info = snapshot(root)
    base = (baseline or BASE / (root.name+'.pdf')).resolve()
    require(base.is_file() and not base.is_relative_to(OUT.resolve()), 'Missing or invalid baseline')
    with pymupdf.open(base) as doc:
        require(len(doc) and not doc.needs_pass, 'Unreadable baseline')
        revision,branch,entries=import_report(doc)
    files=inventory(root)
    checks=compare(root,revision,entries,files)
    info.update(original_commit=revision,locations=entries,source_digest=fingerprint(files),
                files_read=sum(len(v)==64 for v in files.values()),checks=checks)
    info.update(baseline=str(base), baseline_sha256=sha(base), baseline_ref=f'{branch} / {revision}' if revision else '',
                started=datetime.now(timezone.utc).isoformat(), expected_ids=[],
                gaps=['Coverage has not been verified.'], items=[])
    for entry in entries:
        key=entry['id']
        info['expected_ids'].append(key)
        location=entry['path']+':'+str(entry['line'])
        if entry['kind']=='HIST':
            location+=' at '+entry['origin']
        info['items'].append(dict(id=key,title=location,severity=entry['severity'],
            result='UNVERIFIED', evidence='Independent verification pending.',
            next='Review the acceptance criteria and attach the relevant test record.'))
    print(f"Read {info['files_read']} worktree files. Baseline locations: {len(checks)}")
    print(dict(Counter(v.split(':')[0] for v in checks.values())))
    src.parent.mkdir(parents=True, exist_ok=True)
    with src.open('x',encoding='utf8') as f:
        json.dump(info,f,indent=2)


def evaluate(data):
    require(str(data['baseline_ref']).strip(), 'Identify baseline revision')
    ids = [r['id'] for r in data['items']]
    require(sorted(ids)==sorted(data['expected_ids']) and len(ids)==len(set(ids)),
            'Duplicate or missing original IDs')
    for r in data['items']:
        require(re.fullmatch('[A-Za-z0-9._-]{1,30}',r['id']), 'Use short stable IDs')
        require(r['result'] in COLORS and r['severity'] in
                ('CRITICAL','HIGH','MEDIUM','LOW','UNRATED'), 'Unknown rating')
        for k in ('title','evidence','next'):
            require(isinstance(r[k],str) and r[k].strip(), 'Missing '+k)
        if r['result']!='UNVERIFIED':
            require(r.get('tested_commit')==data['commit'], 'Test revision mismatch')
        if r['result']=='FIXED':
            require(r.get('regression','').strip() and not data['dirty'],
                    'Closure requires a clean target and regression evidence')
        if r['result']=='FIXED' and r['id'] in data['checks']:
            require(r.get('resolution','').strip(), 'Explain how the original condition was resolved')
    require(set(data['checks']).issubset(ids), 'Missing a mapped location')
    counts=Counter(r['result'] for r in data['items'])
    verdict='PASS'
    if not ids or data['dirty'] or data['gaps'] or counts['UNVERIFIED']:
        verdict='INCOMPLETE'
    if any(counts[k] for k in ('OPEN','PARTIAL','REGRESSED')):
        verdict='FAIL'
    return verdict,counts


def render(data,path):
    verdict,counts=evaluate(data)
    pair = (os.getenv('REPORT_FONT_REGULAR'), os.getenv('REPORT_FONT_BOLD'))
    candidates = [pair, ('C:/Windows/Fonts/calibri.ttf', 'C:/Windows/Fonts/calibrib.ttf'),
                  ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                   '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
    for fonts in candidates:
        if all(f and Path(f).is_file() for f in fonts):
            for key, font in zip(('Body', 'Bold'), fonts):
                pdfmetrics.registerFont(TTFont(key, font))
            break
    else:
        raise FileNotFoundError('Set REPORT_FONT_REGULAR and REPORT_FONT_BOLD to local TTF files.')
    def p(s,size=9,bold=False,color='#152842'):
        return Paragraph(escape(str(s)),ParagraphStyle('p',fontName='Bold' if bold else 'Body',
                          fontSize=size,leading=size*1.32,textColor=HexColor(color)))
    def table(rows,widths):
        cells=[]
        style=[('GRID',(0,0),(-1,-1),.45,HexColor('#CAD4DF')),
               ('BACKGROUND',(0,0),(-1,0),HexColor('#193656')),
               ('VALIGN',(0,0),(-1,-1),'TOP'),
               ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]
        for j,row in enumerate(rows):
            cells.append([p(v,8.6,not j or v in COLORS,'#FFFFFF' if not j else '#152842') for v in row])
            if j and row[3] in COLORS:
                style.append(('BACKGROUND',(3,j),(3,j),HexColor(COLORS[row[3]])))
        return LongTable(cells,colWidths=widths,repeatRows=1,style=style)
    title='SECURITY RETEST   /   '+data['project']
    doc=SimpleDocTemplate(str(path),pagesize=landscape(A4),leftMargin=35,rightMargin=35,
                          topMargin=36,bottomMargin=40,title=title,subject=data['started'])
    color={'PASS':'#126341','FAIL':'#AB2828','INCOMPLETE':'#955505'}[verdict]
    story=[p(title,17,True),Spacer(1,8),p('QA decision: '+verdict,13,True,color),Spacer(1,8),
           p('Baseline: '+data['baseline_ref']+'   |   '+Path(data['baseline']).name),
           p('Target: '+data['branch']+'   /   '+data['commit']+(' (local changes)' if data['dirty'] else ' (clean)')),
           p(f"Worktree: {data['files_read']} files read. Source checks use working files, including uncommitted edits. History is separate."),
           p('Review started: '+data['started']+'   |   Scope: previously reported findings only'),
           Spacer(1,12),table([list(COLORS),[counts[k] for k in COLORS]],[152]*5),Spacer(1,12)]
    if data['gaps'] or not data['items']:
        story.append(p('Coverage limits',11,True))
        for gap in data['gaps'] or ['No baseline items were assessed.']:
            story.append(p(gap))
        story.append(Spacer(1,10))
    rows=[['Original ID','Finding / location','Severity','QA status','Evidence and regression','Next action']]
    for r in data['items']:
        rows.append([r['id'],r['title'],r['severity'],r['result'],
                     ' '.join(filter(None,[data['checks'].get(r['id']),r['evidence'],r.get('resolution'),r.get('regression')])),r['next']])
    if data['items']:
        story.append(table(rows,[73,145,68,80,221,173]))
    def footer(c,doc):
        c.setFont('Body',8)
        c.drawString(41,22,'QA   /   '+data['project']+'   /   '+data['commit'][:12])
        c.drawRightString(800,22,'Page '+str(doc.page))
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    with pymupdf.open(path) as pdf:
        text=''.join(''.join(page.get_text().split()) for page in pdf)
        require(verdict in text and all(r['id'] in text for r in data['items']), 'PDF validation failed')


def run(cmd,root,src,baseline=None):
    root,src=root.resolve(),src.resolve()
    require(not any(src.is_relative_to(x.resolve()) for x in (root,OUT,BASE)), 'Use separate temporary workspace')
    if cmd=='prepare':
        prepare(root,src,baseline)
        return
    data=json.loads(src.read_text(encoding='utf-8-sig'))
    current=snapshot(root)
    require(all(data[k]==v for k,v in current.items()), 'Target revision or state changed')
    require(sha(Path(data['baseline']))==data['baseline_sha256'],'Baseline changed')
    files=inventory(root)
    require(fingerprint(files)==data['source_digest'], 'Worktree contents changed. Run prepare again.')
    require(compare(root,data['original_commit'],data['locations'],files)==data['checks'],
            'Source comparison changed. Restart the review.')
    preview=src.with_name('preview.pdf')
    receipt=src.with_name('preview.sha256')
    if cmd=='preview':
        render(data,preview)
        receipt.write_text(sha(src)+sha(preview))
        print(preview)
        return
    require('Coverage has not been verified.' not in data['gaps'], 'Review baseline coverage before publishing')
    require(all(r['evidence']!='Independent verification pending.' for r in data['items']),
            'Review every location before publication')
    require(receipt.read_text()==sha(src)+sha(preview),'Preview changed. Regenerate and verify.')
    OUT.mkdir(parents=True,exist_ok=True)
    dest=OUT/(root.name+'.pdf')
    require(not dest.is_symlink() and dest.resolve()!=Path(data['baseline']).resolve(),'Unsafe destination')
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        staged=Path(tmp)/'checked.pdf'
        staged.write_bytes(preview.read_bytes())
        require(receipt.read_text()==sha(src)+sha(staged),'Preview mismatch')
        if dest.exists():
            with pymupdf.open(dest) as old:
                previous=old.metadata.get('subject','')
                if old.metadata.get('title','').startswith('SECURITY RETEST   /   ') and previous:
                    require(previous <= data['started'],'A newer retest already exists')
        require(snapshot(root)==current and fingerprint(inventory(root))==data['source_digest'],'Target changed')
        os.replace(staged,dest)
    print(dest)


if __name__=='__main__':
    cli=argparse.ArgumentParser()
    cli.add_argument('cmd',choices=['prepare','preview','publish'])
    cli.add_argument('root',type=Path)
    cli.add_argument('src',type=Path)
    cli.add_argument('--baseline',type=Path)
    args=cli.parse_args()
    run(args.cmd,args.root,args.src,args.baseline)
