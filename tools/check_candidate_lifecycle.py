"""Enforce author-rejected candidate exclusion without weakening accepted gates."""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]

def main():
    manifest=json.loads((ROOT/'Design/CHAPTER04_REJECTED_CANDIDATES_v1.3.07.04.06.json').read_text())
    for item in manifest['delete']:
        assert not (ROOT/item['path']).exists(), f"Rejected candidate restored: {item['path']}"
    workflows='\n'.join(p.read_text() for p in (ROOT/'.github/workflows').glob('*.y*ml'))
    workflows += '\n' + (ROOT/'tools/browser_suites.json').read_text()
    workflows += '\n' + (ROOT/'tools/preflight_suites.json').read_text()
    assert 'test_franck_hertz_interactive' not in workflows, 'Rejected candidate runtime gate restored'
    for name in ('test_franck_hertz.py','check_chapter04_f10_f11.py','check_franck_hertz_reference.py','test_f10_f11_browser.py'):
        assert name in workflows and (ROOT/'tools'/name).is_file(), f'Missing accepted static gate: {name}'
    for p in list((ROOT/'Chapter_4').glob('*.ipynb'))+list((ROOT/'_static').rglob('*.html')):
        assert 'franck-hertz-interactive.html' not in p.read_text(), f'Rejected interactive referenced: {p}'
    from test_franck_hertz_video_candidate import test_source
    test_source()
    print('Rejected candidate exclusion and accepted Franck–Hertz static gates passed.')

if __name__=='__main__': main()
