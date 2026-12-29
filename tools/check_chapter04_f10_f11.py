"""Protect both accepted Franck–Hertz figures, sources and presentations."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from check_chapter04_f09 import FigureParser

ROOT=Path(__file__).resolve().parents[1]
REGISTRY=ROOT/'Design/CHAPTER04_F10_F11_ACCEPTED_BASELINE.json'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

# Reuse the native figure parser without altering the protected F09 checker.
class NativeFigureParser(FigureParser):
    def __init__(self,label):
        super().__init__()
        self.label=label
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='figure' and attrs.get('id')==self.label:
            self.active=True
            self.figures+=1
        if self.active:
            if tag=='img': self.images.append(attrs)
            if tag=='figcaption': self.caption=True; self.caption_count+=1
            if tag=='a' and self.caption: self.links.append(attrs.get('href',''))

def verify(html=None):
    reg=json.loads(REGISTRY.read_text())
    assert reg['accepted_version']=='1.3.06.10' and reg['integrated_version']=='1.3.06.10.01'
    assert len(reg['author_approved_criteria'])==4 and not reg['requested_revisions']
    for name,h in reg['sha256'].items():
        assert digest(ROOT/name)==h,name
    nb=json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
    text='\n'.join(''.join(c['source']) for c in nb['cells'])
    for label, spec in reg['figures'].items():
        file=spec['file']
        active='Chapter_4/'+file
        assert reg['sha256'][active]==reg['sha256'][spec['accepted_source']]
        blocks=re.findall(r'^\x60{3}\{figure\} '+re.escape(file)+r'\n.*?^\x60{3}$',text,re.M|re.S)
        assert len(blocks)==1 and hashlib.sha256(blocks[0].encode()).hexdigest()==reg['presentation_sha256'][label],label
        assert text.count(':name: '+label)==1 and ':alt: '+spec['alt'] in blocks[0]
        if html is not None:
            page=html/'Chapter_4/structure-of-the-atom.html'
            parser=NativeFigureParser(label.lower())
            parser.feed(page.read_text())
            assert parser.figures==parser.caption_count==len(parser.images)==1,label
            image=parser.images[0]
            assert 'custom-wide-figure' in image.get('class','').split() and image.get('alt')==spec['alt'],label
            src=urlsplit(image['src'])
            assert not src.scheme and not src.netloc
            target=(page.parent/unquote(src.path)).resolve()
            assert target.is_relative_to(html.resolve()) and digest(target)==reg['sha256'][active],label
            caption=' '.join(parser.text)
            assert spec['number'] in caption and spec['credit'] in caption and spec['historical_reference'] in parser.links,label
            if label=='FH-voltage-fig':
                refs=[urlsplit(h) for h in parser.links if unquote(urlsplit(h).path).endswith('/Franck-Hertz-Experiment-VH1914.pdf')]
                assert len(refs)==1 and not refs[0].scheme and not refs[0].netloc
                pdf=(page.parent/unquote(refs[0].path)).resolve()
                assert pdf.is_relative_to(html.resolve()) and digest(pdf)==reg['sha256']['_static/references/Franck-Hertz-Experiment-VH1914.pdf']
    print(f"F10–F11 acceptance: {len(reg['sha256'])} file hashes + {len(reg['presentation_sha256'])} presentation blocks passed")
    if html: print('Exact rendered assets, numbering, alt text, credits and local primary paper passed.')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--html',type=Path);verify(p.parse_args().html)
