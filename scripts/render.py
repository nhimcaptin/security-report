"""Render sanitized security assessment JSON using the landscape report template."""
import json,sys
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
from reportlab.platypus import SimpleDocTemplate,Paragraph,LongTable,TableStyle,PageBreak,Spacer

sections={
'summary':([148,182,182,218],7.68,'Assessment metric|Source code|Scope / Details|Notes and recommendations'),
'priorities':([148,182,182,218],7.68,''),
'findings':([17,51,23,37,62,101,90,62,147,135],7.2,'No.|Project|ID|Severity|Category|Finding|Location (file / line)|Detection method|Description and impact|Remediation'),
'xss':([55,170,38,62,95,135,175],7,'XSS ID|Repository-relative file|Line|Severity|Evidence / Status|Risk and rationale|Remediation and verification'),
'secrets':([62,82,76,131,27,90,110,155],6.12,'Project|Detection source|Secret type / Rule|File|Line|Commit / Git status|Value (redacted)|Required action'),
'packages':([56,43,56,87,56,37,118,81,43,143],5.52,'Project|Tool|Lockfile|Package|Current version|Severity|CVSS / Sample CVEs|Fixed version|CVE count|Short description'),
'actions':([28,84,84,169,290,75],8.28,'No.|Time frame|Project|Priority action|Implementation steps|Status')}
palette={'CRITICAL':('#FDE2E2','#B22222'),'HIGH':('#FFEBD9','#A74010'),'MEDIUM':('#FFF5BF','#865800'),'LOW':('#DDF1FF','#16618C')}
def para(text,size,bold=False,color='#10182C',center=False):
    style=ParagraphStyle('cell',fontName='B' if bold else 'R',fontSize=size,leading=size*1.36,textColor=HexColor(color),alignment=int(center))
    return Paragraph(escape(str(text)).replace('\n','<br/>'),style)
def xss_summary(data):
    rows = data.get('xss', [])
    if not isinstance(rows, list):
        raise ValueError('xss must be a list')
    if not rows:
        return data.get('xss_note') or 'XSS review status unknown. No location evidence was supplied.'
    seen, ids = set(), set()
    for n, row in enumerate(rows, 1):
        if not isinstance(row, list) or len(row) != 7 or any(
            not isinstance(v, (str, int)) or not str(v).strip() for v in row
        ):
            raise ValueError(f'xss row {n}: expected seven nonempty fields')
        ref, path, line, severity = row[:4]
        if not str(line).isdecimal() or int(line) < 1:
            raise ValueError(f'xss row {n}: expected a positive line number')
        if severity not in (*palette, 'UNRATED'):
            raise ValueError(f'xss row {n}: invalid severity')
        location = (path.replace(chr(92), '/'), int(line))
        if location in seen or ref in ids:
            raise ValueError(f'xss row {n}: duplicate location or ID')
        seen.add(location)
        ids.add(ref)
    return data.get('xss_note') or f'Locations: {len(seen)} | Files: {len({p for p, _ in seen})}. See evidence status for each location.'


def main(src,dst):
    data=json.loads(Path(src).read_text(encoding='utf-8-sig'))
    scope=data.get('scope','source')
    if scope not in ('source','manifest','lockfile') or not data.get('summary'):
        raise ValueError('Specify scope and a nonempty summary')
    if scope=='source' and data.get('packages'):
        raise ValueError('Package rows excluded in source mode')
    import os
    pair = (os.getenv('REPORT_FONT_REGULAR'), os.getenv('REPORT_FONT_BOLD'))
    candidates = [pair, ('C:/Windows/Fonts/calibri.ttf', 'C:/Windows/Fonts/calibrib.ttf'),
                  ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
                   '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf')]
    for fonts in candidates:
        if all(f and Path(f).is_file() for f in fonts):
            for key, font in zip(('R', 'B'), fonts):
                pdfmetrics.registerFont(TTFont(key, font))
            break
    else:
        raise FileNotFoundError('Set REPORT_FONT_REGULAR and REPORT_FONT_BOLD to local TTF files.')
    story=[]
    for key,(widths,size,labels) in sections.items():
        rows=data.get(key,[])
        if key == 'xss':
            note = xss_summary(data)
            if not rows:
                continue
            title = data.get('xss_title') or 'Cross-site scripting (XSS) review'
            story.extend([PageBreak(), LongTable([[para(title,10.8,True,'#FFFFFF')]],
                          colWidths=[sum(widths)], style=[('BACKGROUND',(0,0),(-1,-1),HexColor('#10182C'))]),
                          Spacer(1,5), para(note,8), Spacer(1,9)])
        elif rows and story:
            story.append(Spacer(1,16) if key in ('priorities','findings') else PageBreak())
        if not rows: continue
        if key=='summary':
            story.extend([LongTable([[para(data['title'],10.8,True,'#FFFFFF')]],colWidths=[730],style=[('BACKGROUND',(0,0),(-1,-1),HexColor('#10182C')),('TOPPADDING',(0,0),(-1,-1),5),('BOTTOMPADDING',(0,0),(-1,-1),5)]),Spacer(1,4),para(data['subtitle'],7.68),Spacer(1,10)])
        if labels: rows=[data.get('headers',{}).get(key,labels.split('|'))]+rows
        matrix=[]
        style=TableStyle([('GRID',(0,0),(-1,-1),.5,HexColor('#C7D0DE')),('VALIGN',(0,0),(-1,-1),'TOP')])
        for side in ('LEFT','RIGHT','TOP','BOTTOM'):
            style.add(side+'PADDING',(0,0),(-1,-1),2 if side in ('LEFT','RIGHT') else size*.68)
        for j,row in enumerate(rows):
            if not isinstance(row,list) or len(row)!=len(widths):raise ValueError(f'{key} row {j}: expected {len(widths)} columns')
            head=bool(labels and j==0)
            cells=[]
            for i,v in enumerate(row):
                if key=='secrets' and i==6 and not head:v=data.get('redacted','Redacted')
                bg,fg=('#1F385D','#FFFFFF') if head else palette.get(v,('#FFFFFF','#10182C'))
                style.add('BACKGROUND',(i,j),(i,j),HexColor(bg))
                cells.append(para(v,size*1.09 if head else size,head or v in palette or (key in ('summary','priorities') and i==0),fg,head or v in palette))
            matrix.append(cells)
        story.append(LongTable(matrix,colWidths=widths,style=style,repeatRows=int(bool(labels)),hAlign='LEFT'))
    from io import BytesIO
    buf=BytesIO()
    SimpleDocTemplate(buf,pagesize=(841.68,595.2),leftMargin=48,rightMargin=46,topMargin=66,bottomMargin=60,title=data['title']).build(story)
    with open(dst,'xb') as f:f.write(buf.getvalue())
if __name__=='__main__':main(*sys.argv[1:])
