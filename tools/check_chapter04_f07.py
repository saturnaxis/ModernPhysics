"""Verify exact author-approved hydrogen assets and native complementary tabs."""
import argparse
import hashlib
import json
import re
from pathlib import Path
from urllib.parse import unquote, urlsplit
from bs4 import BeautifulSoup

ROOT=Path(__file__).resolve().parents[1]
LABEL='hydrogen-spectrum-fig'
FILES=('F07-hydrogen-balmer-spectrum.svg', 'F07-hydrogen-transitions-v1.3.06.07.01.svg', 'hydrogen_spectrum.gif')
TABS=('Calculated spectrum', 'Transitions', 'Original illustration')

def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    p=argparse.ArgumentParser();p.add_argument('--html',type=Path);args=p.parse_args()
    reg=json.loads((ROOT/'Design/CHAPTER04_F07_ACCEPTED_BASELINE.json').read_text())
    for name,h in reg['sha256'].items():
        assert digest(ROOT/name)==h,name
    assert reg['accepted_version']=='1.3.06.07.01' and reg['integrated_version']=='1.3.06.07.02'
    assert len(reg['author_approved_criteria'])==4
    for file in FILES[:2]:
        assert reg['sha256']['Chapter_4/'+file]==reg['sha256']['Design/candidates/hydrogen/'+file]
    nb=json.loads((ROOT/'Chapter_4/structure-of-the-atom.ipynb').read_text())
    text='\n'.join(''.join(c['source']) for c in nb['cells'])
    matches=re.findall(r'^``````\{etamu-tabbed-figure\}\n:name: hydrogen-spectrum-fig\n.*?^``````$',text,re.M|re.S)
    assert len(matches)==1 and hashlib.sha256(matches[0].encode()).hexdigest()==reg['presentation_sha256'][LABEL]
    assert text.count(':name: '+LABEL)==1 
    assert 'src="hydrogen_spectrum.gif"' in text
    if args.html:
        page=args.html/'Chapter_4/structure-of-the-atom.html'
        soup=BeautifulSoup(page.read_text(),'html.parser')
        figs=soup.select('figure#'+LABEL)
        assert len(figs)==1 and 'etamu-tabbed-figure' in figs[0].get('class',[])
        fig=figs[0]
        tabs=fig.select(':scope > .sd-tab-set')
        assert len(tabs)==1
        radios=tabs[0].select(':scope > input[type=radio]')
        labels=tabs[0].select(':scope > label.sd-tab-label')
        panels=tabs[0].select(':scope > .sd-tab-content')
        assert len(radios)==len(labels)==len(panels)==3
        assert [x.get_text(strip=True) for x in labels]==list(TABS)
        assert radios[0].has_attr('checked') and all(not r.has_attr('checked') for r in radios[1:])
        assert len({r['name'] for r in radios})==1 and len({r['id'] for r in radios})==3
        for i,(radio,label,panel,file) in enumerate(zip(radios,labels,panels,FILES)):
            assert label['for']==radio['id'] and label['aria-controls']==panel['id']
            assert radio.find_next_sibling()==label and label.find_next_sibling()==panel
            imgs=panel.select('img')
            assert len(imgs)==1 and 'etamu-fit-figure' in imgs[0].get('class',[])
            assert imgs[0]['alt']==reg['alt'][file]
            src=urlsplit(imgs[0]['src'])
            assert not src.scheme and not src.netloc
            path=(page.parent/unquote(src.path)).resolve()
            assert path.is_relative_to(args.html.resolve()) and digest(path)==reg['sha256']['Chapter_4/'+file]
        captions=fig.select(':scope > figcaption')
        assert len(captions)==1 and 'Fig. 4.7' in captions[0].get_text()
        assert 'original ModernPhysics artwork' in captions[0].get_text() and 'Original illustration:' in captions[0].get_text()
        assert reg['reference_url'] in [a.get('href') for a in captions[0].select('a')]
        print('Exact rendered F07 SVGs, native tabs/order/default, Fig. 4.7, alt and shared caption passed.')
    print(f"F07 acceptance: {len(reg['sha256'])} file hashes + one presentation block passed")

if __name__=='__main__':main()
