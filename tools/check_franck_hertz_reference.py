"""Ensure the student-facing PDF link resolves to the exact supplied paper."""
import argparse
import hashlib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote

ROOT=Path(__file__).resolve().parents[1]
NAME='Franck-Hertz-Experiment-VH1914.pdf'
PAPER=ROOT/'_static/references'/NAME

class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.targets=[]
    def handle_starttag(self,tag,attrs):
        if tag=='a':
            url=urlsplit(dict(attrs).get('href',''))
            if unquote(url.path).endswith('/'+NAME) or unquote(url.path)==NAME:
                assert not url.scheme and not url.netloc, 'Primary reference must be local'
                self.targets.append(unquote(url.path))

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--html',type=Path,required=True)
    root=arg.parse_args().html.resolve()
    page=root/'Chapter_4/structure-of-the-atom.html'
    parser=Links()
    parser.feed(page.read_text())
    assert parser.targets,'Missing student-facing primary paper link'
    for link in parser.targets:
        target=(page.parent/link).resolve()
        assert target.is_relative_to(root) and target.is_file(),link
        assert hashlib.sha256(target.read_bytes()).digest()==hashlib.sha256(PAPER.read_bytes()).digest(),link
    print('Exact local Franck–Hertz primary reference link verified.')

if __name__=='__main__':
    main()
