"""Protect approved detector bytes, original notebook and native F05 integration."""
import argparse
import hashlib
import json
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit
from rutherford_detector_history import ROOT, APPROVED, ACTIVE, digest, original_notebook, verify_candidate

from moseley_interactive_history import historical_path as moseley_history_path

REG = ROOT/'Design/CHAPTER04_RUTHERFORD_DETECTOR_ACCEPTED_BASELINE.json'

class NativeFigure(HTMLParser):
    def __init__(self):
        super().__init__()
        self.active = False
        self.count = 0
        self.frames = []
        self.links = []
        self.labels = []
        self.label = False
        self.radios = []
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == 'figure' and a.get('id') == 'fraction-scattered-fig':
            self.active = True
            self.count += 1
        if not self.active: return
        if tag == 'iframe': self.frames.append(a)
        if tag == 'a': self.links.append(a.get('href',''))
        if tag == 'label' and 'sd-tab-label' in a.get('class','').split(): self.label = True
        if tag == 'input' and a.get('type') == 'radio': self.radios.append(a)
    def handle_endtag(self, tag):
        if tag == 'figure': self.active = False
        if tag == 'label': self.label = False
    def handle_data(self, data):
        if self.active and self.label and data.strip(): self.labels.append(data.strip())

def main():
    p=argparse.ArgumentParser(); p.add_argument('--html',type=type(ROOT)); args=p.parse_args()
    reg=json.loads(REG.read_text())
    for name,h in reg['sha256'].items():
        assert digest(moseley_history_path(name))==h, name
    for name in ('CHAPTER04_RUTHERFORD_DETECTOR_CANDIDATE.json','CHAPTER04_RUTHERFORD_DETECTOR_TOGGLE_CANDIDATE.json'):
        verify_candidate(json.loads((ROOT/'Design'/name).read_text()))
    assert hashlib.sha256(original_notebook()).hexdigest()==reg['original_notebook_sha256']
    assert ACTIVE.read_bytes()==(APPROVED/ACTIVE.name).read_bytes()
    if args.html:
        page=args.html/'Chapter_4/structure-of-the-atom.html'
        parser=NativeFigure(); parser.feed(page.read_text())
        assert parser.count==len(parser.frames)==1
        assert parser.labels==['Figure','Interactive'],parser.labels
        assert len(parser.radios)==2 and 'checked' in parser.radios[0] and 'checked' not in parser.radios[1]
        f=parser.frames[0]
        assert f.get('title')=='Rutherford scattering detector interactive'
        assert f['src'] in parser.links
        url=urlsplit(f['src']); assert not url.scheme and not url.netloc
        target=(page.parent/unquote(url.path)).resolve()
        assert target.is_relative_to(args.html.resolve()) and digest(target)==digest(ACTIVE)
        print('Rendered F05 static-first native tabs, exact local interactive, title and fallback passed.')
    print(f"Detector acceptance: {len(reg['sha256'])} file hashes, exact original notebook and promotion passed.")

if __name__=='__main__': main()
