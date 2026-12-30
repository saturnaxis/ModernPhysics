"""Verify the sole authorized F09 presentation change and historical candidate bytes."""
import hashlib
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
HISTORY=ROOT/'Design/candidates/moseley-interactive-v1.3.07.04.02-history'
APPROVED=ROOT/'Design/candidates/moseley-interactive-v1.3.07.04.01'
NOTEBOOK=ROOT/'Chapter_4/structure-of-the-atom.ipynb'
ACTIVE=ROOT/'_static/moseley-interactive.html'
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def prior_notebook():
    def fragment(s):
        return ''.join('    '+json.dumps(line,ensure_ascii=False)+',\n' for line in s.splitlines(keepends=True))
    old=(HISTORY/'F09-original-presentation.md').read_text()+'\n'
    new=(APPROVED/'proposed-F09-tabs.md').read_text()
    from check_classical_collapse import prior_notebook_bytes
    raw=prior_notebook_bytes().decode()
    assert raw.count(fragment(new))==1
    return raw.replace(fragment(new),fragment(old),1).encode()
def historical_path(name):
    containment=ROOT/'Design/candidates/moseley-containment-v1.3.07.04.04-history'/name
    if containment.is_file(): return containment
    archived=HISTORY/Path(name).name
    return archived if name.startswith('tools/') and archived.is_file() else ROOT/name
def verify_candidate(reg):
    for name,h in reg['sha256'].items():
        assert digest(historical_path(name))==h,name
    assert hashlib.sha256(prior_notebook()).hexdigest()==reg['original_notebook_sha256']
    assert ACTIVE.read_bytes()==(APPROVED/ACTIVE.name).read_bytes()
