"""Verify author-accepted F05 assets and exact source/rendered presentation."""
import argparse
import hashlib
import json
import re
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from rutherford_detector_history import historical_path, HISTORY, APPROVED

ROOT=Path(__file__).resolve().parents[1]
ACTIVE='Chapter_4/F05-differential-scattering.svg'
LABEL='fraction-scattered-fig'

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

class FigureParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active=False
        self.figures=0
        self.images=[]
        self.caption=False
        self.caption_count=0
        self.text=[]
        self.links=[]

    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='figure' and attrs.get('id')==LABEL:
            self.active=True
            self.figures+=1
        if self.active:
            if tag=='img': self.images.append(attrs)
            if tag=='figcaption': self.caption=True; self.caption_count+=1
            if tag=='a' and self.caption: self.links.append(attrs.get('href',''))

    def handle_endtag(self,tag):
        if self.active and tag=='figcaption': self.caption=False
        if self.active and tag=='figure': self.active=False

    def handle_data(self,data):
        if self.caption: self.text.append(data)

def main():
    p=argparse.ArgumentParser();p.add_argument('--html',type=Path);args=p.parse_args()
    reg=json.loads((ROOT/'Design/CHAPTER04_F05_ACCEPTED_BASELINE.json').read_text())
    for name,h in reg['sha256'].items():
        assert digest(historical_path(name))==h, name
    assert reg['accepted_version']=='1.3.06.05.01' and reg['integrated_version']=='1.3.06.05.02'
    assert len(reg['author_approved_criteria'])==5
    assert reg['sha256'][ACTIVE]==reg['sha256'][reg['accepted_source']]
    nb=json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
    text='\n'.join(''.join(c['source']) for c in nb['cells'])
    previous=HISTORY/'F05-original-presentation.md'
    assert digest(previous)==reg['presentation_sha256'][LABEL]
    proposal=(APPROVED/'proposed-F05-tabs.md').read_text().rstrip()
    assert text.count(proposal)==1
    assert 'original ModernPhysics artwork' in proposal
    assert text.count(':name: '+LABEL)==1 and 'src="particle_deflection.png"' not in text
    if args.html:
        page=args.html/'Chapter_4/structure-of-the-atom.html'
        parser=FigureParser();parser.feed(page.read_text())
        assert parser.figures==parser.caption_count==len(parser.images)==1
        img=parser.images[0]
        assert 'etamu-fit-figure' in img.get('class','').split()
        assert img.get('alt')==reg['alt']
        src=urlsplit(img['src'])
        assert not src.scheme and not src.netloc
        target=(page.parent/unquote(src.path)).resolve()
        assert target.is_relative_to(args.html.resolve()) and digest(target)==reg['sha256'][ACTIVE]
        caption=' '.join(parser.text)
        assert 'Fig. 4.5' in caption and 'representative alpha-particle trajectory' in caption and 'original ModernPhysics artwork' in caption
        assert reg['reference_url'] in parser.links
        print('Exact rendered F05 SVG, figure ID, width class, caption credit and alt text passed.')
    print(f"F05 acceptance: {len(reg['sha256'])} file hashes + one presentation block passed")

if __name__=='__main__': main()
