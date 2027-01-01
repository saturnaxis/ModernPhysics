"""Pure command planning for separately authorized protected rehearsal; no execution."""
import re
from bootstrap_resolution import BOOTSTRAP, LIVE_URL, require, hexid

def refs(case):
    require(case in ("success","stale","existing","partial"),"invalid rehearsal case")
    return ("refs/heads/review/atomic-transport-19-05-"+case,
            "refs/tags/preview-rehearsal/atomic-transport-19-05-"+case)

def atomic_plan(case, expected, child, tag, *, expected_tag=""):
    require(all(hexid(x,40) for x in (expected,child,tag)),"invalid object identity")
    require(expected_tag=="" or hexid(expected_tag,40),"invalid tag lease")
    branch, retention=refs(case)
    return ["git","-c","protocol.allow=never","-c","protocol.https.allow=always",
            "push","--atomic","--force-with-lease="+branch+":"+expected,
            "--force-with-lease="+retention+":"+expected_tag,LIVE_URL,
            child+":"+branch,tag+":"+retention]

def classify(case, observed, before, after):
    branch,tag=refs(case)
    require(set(observed)<= {branch,tag} and set(before)<= {branch,tag}
            and set(after)=={branch,tag},"unexpected refs")
    if observed==before: return "original-observed"
    if observed==after: return "proposed-observed-requires-fresh-readback"
    return "conflicting-or-partial"
