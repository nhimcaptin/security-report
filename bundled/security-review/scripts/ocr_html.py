from html.parser import HTMLParser
from pathlib import Path
import re


class Export(HTMLParser):
    """Read comment text only. Never evaluate or embed the original document."""
    def __init__(self):
        super().__init__()
        self.rows=[]
        self.path=''
        self.project=''
        self.stack=[]
        self.row=None

    def handle_starttag(self,tag,attrs):
        if tag in ('br','img','input','meta','link','hr','wbr','source','area','col','embed','base','param','track'):
            if tag=='br':self.handle_data('\n')
            return
        a=dict(attrs)
        cls=set(a.get('class','').split())
        self.stack.append((tag,cls))
        if 'file-path' in cls:self.path=''
        if 'comment-card' in cls:
            self.row=dict(path=self.path.strip(),category=a.get('data-category','other'),
                          severity=a.get('data-severity','unrated'),content='',lines='',
                          existing_code='',suggestion_code='')
            self.rows.append(self.row)

    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,-1,-1):
            if self.stack[i][0]==tag:
                if 'comment-card' in self.stack[i][1]:self.row=None
                if 'code-line' in self.stack[i][1] and self.row is not None:
                    self.row['existing_code']+='\n'
                del self.stack[i:]
                return

    def handle_data(self,text):
        if not self.stack:return
        tags={t for t,c in self.stack}
        if tags.intersection({'style','script','svg'}):return
        cls=set().union(*(c for t,c in self.stack))
        if 'crumb' in cls:self.project+=text
        if 'file-path' in cls and 'comment-file-header' in cls:self.path+=text
        if self.row is None:return
        if 'comment-lines' in cls:self.row['lines']+=text
        elif 'comment-content' in cls:self.row['content']+=text
        elif 'code-existing' in cls and 'line-text' in cls:self.row['existing_code']+=text
        elif 'code-suggestion' in cls and 'code' in tags:self.row['suggestion_code']+=text


def read(path):
    parser=Export()
    parser.feed(Path(path).read_text(encoding='utf-8-sig'))
    parser.close()
    if not parser.rows:raise ValueError('No OCR comment cards found. Use comments JSON.')
    for r in parser.rows:
        numbers=re.findall(r'\d+',r.pop('lines'))
        if not numbers:raise ValueError('Missing line information in OCR export')
        r.update(start_line=int(numbers[0]),end_line=int(numbers[-1]))
        for key in ('existing_code','suggestion_code','content'):
            r[key]=r[key].strip('\n')
    return parser.project.strip(),parser.rows


def match(row,root):
    rel=row['path'].replace(chr(92),'/')
    if not rel or ':' in rel or rel.startswith('/') or '..' in rel.split('/'):return 'invalid'
    path=(root/rel).resolve()
    if not path.is_relative_to(root) or not path.is_file():return 'missing'
    old=row.get('existing_code','').strip()
    if not old:return 'no excerpt'
    lines=path.read_text(encoding='utf-8-sig',errors='replace').splitlines()
    block='\n'.join(lines[row['start_line']-1:row['end_line']]).strip()
    return 'exact' if old==block else 'different'
