"""Inactive reconciliation policy. No network, Git writes or deployment entry point.

Inputs to assess must come from a future trusted publisher's durable intent
and authenticated API reader, never a candidate artifact. A matching response
is a proposal only; this module cannot authorize or finalize publication.
"""
import re
import json
from publish_preview import canonical, digest
from release_policy import publishable

PRODUCTION_ANCHOR = "4f98492407b402918fa2d0105b40ebe31123f116d18efc41479d2db7ac2e493c"
REPO = "saturnaxis/ModernPhysics"

def pending_anchor(journal, expected):
    if journal.head() != expected:
        raise ValueError("stale snapshot head")
    state = journal.state(expected)
    if not state or state.get("status") != "pending":
        raise ValueError("not pending")
    record = __import__("json").loads(journal.git("show", expected+":publication.json"))
    anchor = digest(canonical(record))
    if state.get("anchor") != anchor:
        raise ValueError("transaction anchor mismatch")
    production = record["production"]
    policy = state.get("policy")
    if policy is None:
        if digest(canonical(production)) != PRODUCTION_ANCHOR or len(production["files"]) != 325:
            raise ValueError("historical production inventory mismatch")
    else:
        validate_policy(journal, state["previous"], record, policy)
    if ({k:v for k,v in record["site"].items() if not k.startswith("preview/")} != production["files"]):
        raise ValueError("production inventory mismatch")
    return anchor


def assess(journal, expected, intent, observation):
    anchor = pending_anchor(journal, expected)
    if not intent or not observation:
        raise ValueError("missing deployment evidence")
    if intent.get("mode") != "trusted-publication-intent" or observation.get("mode") != "authenticated-pages-observation":
        raise ValueError("synthetic or unknown evidence")
    if intent.get("synthetic") is not False or observation.get("synthetic") is not False:
        raise ValueError("synthetic evidence")
    for key, value in (("repository", REPO), ("snapshot_head", expected), ("anchor", anchor)):
        if intent.get(key) != value or observation.get(key) != value:
            raise ValueError("identity mismatch: "+key)
    for key in ("run_id", "run_attempt", "artifact_id", "deployment_id"):
        value = intent.get(key)
        if type(value) is not int or value <= 0 or observation.get(key) != value:
            raise ValueError("invalid identity: "+key)
    sha = intent.get("artifact_sha256", "")
    if not re.fullmatch("[0-9a-f]{64}", sha) or observation.get("artifact_sha256") != sha:
        raise ValueError("artifact digest mismatch")
    if observation.get("status") not in ("success", "failure"):
        raise ValueError("unresolved deployment")
    if observation.get("terminal") is not True or observation.get("conflicting") is not False:
        raise ValueError("ambiguous deployment")
    if journal.head() != expected:
        raise ValueError("head changed during assessment")
    return {"status": observation["status"], "anchor": anchor,
            "deployment_id": intent["deployment_id"], "snapshot_head": expected,
            "publication_authorized": False, "authoritative_outcome": None,
            "mode": "inactive-reconciliation-proposal"}

def production_anchor(journal, expected):
    pending_anchor(journal, expected)
    return digest(canonical(json.loads(journal.git("show",expected+":publication.json"))["production"]))

def prior_production(journal, previous):
    # Failed snapshots cannot become the current production baseline.
    prior=journal.last_committed(previous)
    if prior:
        return prior[1]["production"]
    from live_executor import CHILD
    from deployment_evidence import BOOTSTRAP
    state=journal.state(previous)
    while state and state["status"]=="failed":
        previous=state["previous"]
        state=journal.state(previous)
    if previous!=CHILD or not state or state["status"]!="abandoned":
        raise ValueError("no accepted production baseline")
    record=json.loads(journal.git("show",BOOTSTRAP+":publication.json"))["production"]
    if digest(canonical(record))!=PRODUCTION_ANCHOR or len(record["files"])!=325:
        raise ValueError("original production baseline mismatch")
    return record

def validate_policy(journal, previous, record, policy):
    if type(policy) is not dict or set(policy)!={"mode","previous_production_anchor","production_anchor","milestone"}:
        raise ValueError("unrecognized publication policy")
    prior=prior_production(journal,previous)
    prod=record["production"]
    if policy["previous_production_anchor"]!=digest(canonical(prior)) or policy["production_anchor"]!=digest(canonical(prod)):
        raise ValueError("production anchor transition mismatch")
    if policy["mode"]=="preview":
        if prod!=prior or policy["milestone"] is not None:
            raise ValueError("preview cannot change production")
    elif policy["mode"]=="milestone":
        m=policy["milestone"]
        if (type(m) is not dict or set(m)!={"source","run_id","attempt","artifact_id","sha256"}
                or m["source"]!=prod["source"] or not re.fullmatch("[0-9a-f]{40}",m["source"])
                or not re.fullmatch("[0-9a-f]{64}",m["sha256"])
                or any(type(m[k]) is not int or m[k]<=0 for k in ("run_id","attempt","artifact_id"))
                or not publishable(prod["version"])
                or tuple(map(int,prod["version"].split(".")))<=tuple(map(int,prior["version"].split(".")))):
            raise ValueError("unapproved or non-forward milestone baseline")
    else:
        raise ValueError("unknown publication mode")
