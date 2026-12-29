"""Protect the author-accepted Thomson video and its rendered native Watch box."""
import argparse
import hashlib
import json
import sys
from pathlib import Path
from html.parser import HTMLParser
from test_thomson_video_candidate import ROOT, CAND, Tags, test_source

REG=ROOT/'Design/CHAPTER04_THOMSON_VIDEO_ACCEPTED_BASELINE.json'
VIDEO='https://www.youtube.com/embed/JUJPyQtoB5E'
TITLE="Watch: Thomson's Plum Pudding Model of the Atom (2:16)"
PROMPT="As you watch, focus on how the plum-pudding analogy represents the negative electrons embedded in a diffuse positive charge, making the atom electrically neutral."
LINKS=['https://www.youtube.com/@veritasium','https://www.youtube.com/watch?v=JUJPyQtoB5E']

class WatchParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.divs=[]; self.boxes=[]; self.video_count=0
    def handle_starttag(self,tag,attrs):
        attrs=dict(attrs)
        if tag=='div':
            classes=attrs.get('class','').split()
            box={'classes':classes,'frames':[],'links':[],'text':[],'titles':[],'in_title':False} if 'admonition' in classes else None
            self.divs.append(box)
            if box is not None: self.boxes.append(box)
        if tag=='iframe' and attrs.get('src')==VIDEO: self.video_count+=1
        for box in self.divs:
            if box is None: continue
            if tag=='iframe': box['frames'].append(attrs)
            if tag=='a': box['links'].append(attrs.get('href'))
            if tag=='p' and 'admonition-title' in attrs.get('class','').split(): box['in_title']=True
    def handle_endtag(self,tag):
        if tag=='p':
            for box in self.divs:
                if box is not None: box['in_title']=False
        if tag=='div' and self.divs: self.divs.pop()
    def handle_data(self,data):
        for box in self.divs:
            if box is not None:
                box['text'].append(data)
                if box['in_title']: box['titles'].append(data)

def verify_rendered(html):
    parser=WatchParser(); parser.feed(html)
    assert parser.video_count==1, 'Expected exactly one Thomson video'
    boxes=[box for box in parser.boxes if any(f.get('src')==VIDEO for f in box['frames'])]
    assert len(boxes)==1
    box=boxes[0]
    assert 'tip' in box['classes']
    assert ''.join(box['titles']).strip().replace('’',"'")==TITLE
    assert len(box['frames'])==1
    expected=Tags(); expected.feed((CAND/'Thomson-video-v1.3.07.01.html').read_text())
    frame=box['frames'][0]
    for key,value in expected.frames[0].items():
        assert key in frame and (key=='allowfullscreen' or frame[key]==value), key
    assert 'autoplay' not in frame.get('allow','')
    assert box['links']==LINKS
    text=' '.join(''.join(box['text']).split())
    for value in (PROMPT,'Video credit: Derek Muller (Veritasium).','Watch directly on YouTube'):
        assert value in text, value

def verify_source():
    test_source()
    reg=json.loads(REG.read_text())
    for name,digest in reg['sha256'].items():
        assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,name
    nb=json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
    cell=''.join(nb['cells'][0]['source'])
    snippet=(CAND/'watch.md').read_text()
    assert cell.count(snippet)==1
    assert hashlib.sha256(snippet.encode()).hexdigest()==reg['presentation_sha256']
    # Verify optional media does not change reading categories, counts, or diagnostics.
    sys.path.insert(0,str(ROOT/'_ext'))
    from etamu_reading_metadata import classify
    before=json.loads(json.dumps(nb))
    before['cells'][0]['source']=(CAND/'original-cell0.md').read_text().splitlines(keepends=True)
    a,b=classify(before),classify(nb)
    for key in a['counts']:
        if key!='multimedia': assert a['counts'][key]==b['counts'][key],key
    assert a['diagnostics']==b['diagnostics']
    assert b['counts']['multimedia']>a['counts']['multimedia']
    print(f"Thomson acceptance: {len(reg['sha256'])} file hashes + 1 presentation block passed; reading categories unchanged except optional multimedia.")

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--html',type=Path); args=p.parse_args()
    verify_source()
    if args.html:
        verify_rendered((args.html/'Chapter_4/structure-of-the-atom.html').read_text())
        print('Rendered native Watch box, player attributes, text and fallback verified.')
