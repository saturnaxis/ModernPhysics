"""Reproduce the simplified dual-axis candidate with the original dataset."""
import argparse
from pathlib import Path
from generate_franck_hertz_interactive import ROOT,generate as original_generate
CAND=ROOT/'Design/candidates/franck-hertz-interactive-v1.3.07.02.01'
TEMPLATE=ROOT/'tools/templates/franck_hertz_interactive_combined.html'
def generate():
    import re
    data=re.search(r'const HISTORICAL=(.*?);',original_generate()).group(1)
    return TEMPLATE.read_text().replace('__HISTORICAL__',data)
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--out',type=Path,default=CAND/'franck-hertz-interactive.html');a=p.parse_args()
    a.out.write_text(generate())
