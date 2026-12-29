"""Verify pre-integration history without changing historical manifests."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
HISTORY = ROOT/'Design/candidates/rutherford-detector-v1.3.07.03.02-history'
APPROVED = ROOT/'Design/candidates/rutherford-detector-v1.3.07.03.01'
NOTEBOOK = ROOT/'Chapter_4/structure-of-the-atom.ipynb'
ACTIVE = ROOT/'_static/rutherford-detector-interactive.html'

def digest(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def original_notebook():
    def fragment(s):
        return ''.join('    '+json.dumps(line,ensure_ascii=False)+',\n' for line in s.splitlines(keepends=True))
    previous = (HISTORY/'F05-original-presentation.md').read_text()+'\n'
    accepted = (APPROVED/'proposed-F05-tabs.md').read_text()
    from moseley_interactive_history import prior_notebook
    raw = prior_notebook().decode()
    assert raw.count(fragment(accepted)) == 1
    return raw.replace(fragment(accepted),fragment(previous),1).encode()

def historical_path(name):
    archived = HISTORY/Path(name).name
    return archived if name.startswith('tools/') and archived.is_file() else ROOT/name

def verify_candidate(reg):
    for name,h in reg['sha256'].items():
        assert digest(historical_path(name)) == h, name
    assert hashlib.sha256(original_notebook()).hexdigest() == reg['original_notebook_sha256']
    assert ACTIVE.read_bytes() == (APPROVED/ACTIVE.name).read_bytes()
