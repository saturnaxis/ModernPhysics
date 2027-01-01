"""One-time authorized generated-only snapshot bootstrap. Never deploy."""
import base64
import json
import os
import subprocess
import sys
from pathlib import Path
from preview_transaction import SnapshotJournal, REF, ZERO
from publication_rehearsal import rehearsal, ANCHOR
from publish_preview import canonical, digest, inventory

URL="https://github.com/saturnaxis/ModernPhysics.git"

def bootstrap(root, token):
    root=Path(root)
    rehearsal(root,token)
    receipt=json.loads((root/"receipt.json").read_text())
    journal=SnapshotJournal(root/"journal.git")
    pending=receipt["pending"]
    state=journal.state(pending)
    if state["status"]!="pending" or state["previous"]!=ZERO or journal.git("rev-list","--count",pending)!="1":
        raise ValueError("not an initial pending snapshot")
    tx=root/"transaction"
    record=json.loads((tx/"publication.json").read_text())
    if digest(canonical(record["production"]))!=ANCHOR:
        raise ValueError("production anchor mismatch")
    expected=inventory(root/"production")
    if len(expected)!=325:
        raise ValueError("production count mismatch")
    # Authenticate only Git commands targeting the fixed repository.
    env=dict(os.environ,GIT_CONFIG_COUNT="1",
             GIT_CONFIG_KEY_0="http.https://github.com/.extraheader",
             GIT_CONFIG_VALUE_0="AUTHORIZATION: basic "+base64.b64encode(("x-access-token:"+token).encode()).decode(),
             GIT_TERMINAL_PROMPT="0")
    def remote(*args):
        return subprocess.check_output(["git",*args],env=env).decode().strip()
    if remote("ls-remote",URL,REF):
        raise ValueError("snapshot branch already exists; no overwrite")
    # Empty expected ref is an atomic create-only lease.
    remote("--git-dir",str(journal.repo),"push","--force-with-lease="+REF+":",URL,pending+":"+REF)
    if remote("ls-remote",URL,REF).split()!=[pending,REF]:
        raise ValueError("remote head mismatch")
    receiver=root/"remote-verification.git"
    subprocess.run(["git","init","--bare",str(receiver)],check=True)
    remote("--git-dir",str(receiver),"fetch","--no-tags",URL,REF+":"+REF)
    check=SnapshotJournal(receiver)
    check.git("fsck","--full","--no-reflogs")
    if check.head()!=pending or check.state(pending)!=state or check.last_committed(pending) is not None:
        raise ValueError("remote pending state mismatch")
    import hashlib
    paths=check.git("ls-tree","-r","--name-only",pending).splitlines()
    if set(paths)!={"state.json","publication.json"}|{"site/"+p for p in inventory(tx/"site")}:
        raise ValueError("remote generated inventory mismatch")
    for path,sha in inventory(tx/"site").items():
        data=subprocess.check_output(["git","--git-dir",str(receiver),"show",pending+":site/"+path])
        if hashlib.sha256(data).hexdigest()!=sha:
            raise ValueError("remote byte mismatch: "+path)
    if remote("ls-remote",URL,REF).split()!=[pending,REF]:
        raise ValueError("remote head changed during verification")
    print(json.dumps(dict(remote_head=pending,production_files=325,site_files=len(paths)-2,
                          publication_authorized=False,authoritative_outcome=None)))

if __name__=="__main__":
    bootstrap(sys.argv[1],os.environ["GH_TOKEN"])
