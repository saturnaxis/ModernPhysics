"""Inactive snapshot transport. No network entry point or deployment authority."""
import re
import subprocess
from pathlib import Path
from preview_transaction import SnapshotJournal, REF, ZERO

def git(repo,*args):
    return subprocess.check_output(["git","--git-dir",str(repo),*args],text=True).strip()

def persist(journal, target, expected, proposed, *, authorized=False):
    """Rehearse exact-head transport against an isolated local bare receiver.
    A real remote transport requires separate authorization and trusted integration.
    Only pending states may be transported; synthetic final states never qualify.
    """
    if authorized is not True:
        raise ValueError("snapshot transport not authorized")
    if not all(re.fullmatch("[0-9a-f]{40}",x) for x in (expected,proposed)):
        raise ValueError("invalid expected head")
    target=Path(target).resolve()
    receiver=SnapshotJournal(target)
    if target==journal.repo or receiver.head()!=expected or journal.head()!=proposed:
        raise ValueError("stale or invalid snapshot head")
    state=journal.state(proposed)
    if state["status"]!="pending" or state["previous"]!=expected:
        raise ValueError("only a new pending transaction may be transported")
    parents=journal.git("rev-list","--parents","-n","1",proposed).split()[1:]
    if parents!=([expected] if expected!=ZERO else []):
        raise ValueError("unexpected journal ancestry")
    # Never allow a synthetic committed ancestor to become an authoritative baseline.
    if expected!=ZERO:
        raise ValueError("authoritative continuation not enabled")
    lease=expected if expected!=ZERO else ""
    journal.git("-c","protocol.file.allow=always","push",
                "--force-with-lease="+REF+":"+lease,
                str(target),proposed+":"+REF)
    if receiver.head()!=proposed:
        raise ValueError("receiver head mismatch")
    receiver.git("fsck","--full","--no-reflogs")
    return proposed

def recover_pending(target, expected):
    journal=SnapshotJournal(target)
    if journal.head()!=expected or expected==ZERO:
        raise ValueError("stale recovery head")
    state=journal.state(expected)
    if state["status"]!="pending":
        raise ValueError("non-authoritative outcome cannot be recovered")
    return {"status":"pending","anchor":state["anchor"],
            "publication_authorized":False,"authoritative_outcome":None}
