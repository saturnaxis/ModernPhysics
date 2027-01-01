"""Publisher ruleset verification and closed rehearsal entry point."""
import json
from bootstrap_resolution import require
from bootstrap_abandonment import get

ADMIN_EVIDENCE = [{"id":30926023,"enforcement":"active","bypass_actors":[],"conditions":{"ref_name":{"exclude":[],"include":["refs/heads/pages-snapshots","refs/heads/review/atomic-transport-19-05-success","refs/heads/review/atomic-transport-19-05-stale","refs/heads/review/atomic-transport-19-05-existing","refs/heads/review/atomic-transport-19-05-partial"]}},"rules":[{"type":"deletion"},{"type":"non_fast_forward"}]},{"id":30925886,"enforcement":"active","bypass_actors":[],"conditions":{"ref_name":{"exclude":[],"include":["refs/tags/preview-rehearsal/**/*","refs/tags/preview-intent/**/*","refs/tags/preview-retention/**/*","refs/tags/preview-rehearsal/*","refs/tags/preview-intent/*","refs/tags/preview-retention/*"]}},"rules":[{"type":"deletion"},{"type":"non_fast_forward"},{"type":"update"}]}]

def compare_rules(runtime, approved):
    require(approved["bypass_actors"] == [], "administrative bypass evidence missing")
    for key in ("id","enforcement","conditions","rules"):
        require(runtime.get(key)==approved[key],"runtime ruleset mismatch: "+key)
    if "bypass_actors" in runtime:
        require(runtime["bypass_actors"]==approved["bypass_actors"],"runtime bypass mismatch")

def rules(token):
    b=get("/rulesets/30926023",token); t=get("/rulesets/30925886",token)
    for rule, approved in zip((b,t),ADMIN_EVIDENCE):
        if rule["id"]==30926023:
            approved=json.loads(json.dumps(approved))
            actual=set(rule["conditions"]["ref_name"]["include"])
            original=set(approved["conditions"]["ref_name"]["include"])
            require({"refs/heads/pages-snapshots"}<=actual<=original,"journal coverage mismatch")
            approved["conditions"]["ref_name"]["include"]=[x for x in approved["conditions"]["ref_name"]["include"] if x in actual]
        compare_rules(rule,approved)
        require(rule["enforcement"]=="active" and not rule["conditions"]["ref_name"]["exclude"],"ruleset mismatch")
    require("refs/heads/pages-snapshots" in b["conditions"]["ref_name"]["include"],"journal coverage mismatch")
    require({x["type"] for x in b["rules"]}=={"deletion","non_fast_forward"},"branch rules mismatch")
    require({x["type"] for x in t["rules"]}=={"deletion","non_fast_forward","update"} and "refs/tags/preview-rehearsal/*" in t["conditions"]["ref_name"]["include"],"tag rules mismatch")

def run():
    raise ValueError("Protected remote rehearsal closed by author acceptance; no further writes")

if __name__ == "__main__":
    run()
