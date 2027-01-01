"""Read-only hosted rehearsal. No remote writes, submission or finalization."""
import json
import os
import sys
from pathlib import Path
from trusted_publisher import inspect_approved, ACTIVATED, PreIntentRetention
from deployment_evidence import hexid, require
from publish_preview import canonical, digest
from publication_rehearsal import rehearsal

# Pinned from the separately accepted hosted run, not candidate contents.
APPROVAL = dict(source="ed8000d8aca2271054fb2279b336ead163deb956", run_id=52828962591, attempt=1,
                artifact_id=18273349446,
                sha256="2fa5511af6526b00e26f0e0bbdff30113e8033fe6c9ff4ee31a6ad6635d2010f")

def read_retained(token, custody):
    require(type(custody) is dict and set(custody) ==
            {"snapshot_head", "tag_sha", "bundle_sha256", "intent_sha256"},
            "independent custody required")
    require(all(hexid(custody[k], n) for k,n in
                (("snapshot_head",40),("tag_sha",40),("bundle_sha256",64),("intent_sha256",64))),
            "invalid custody")
    raw = PreIntentRetention(token).read_intent(custody["snapshot_head"],
                custody["tag_sha"], custody["bundle_sha256"])
    bundle = json.loads(raw)
    require(canonical(bundle) == raw and bundle.get("schema") == 1
            and bundle.get("mode") == "pre-submission-intent"
            and bundle.get("snapshot_head") == custody["snapshot_head"]
            and bundle.get("intent_sha256") == custody["intent_sha256"]
            and digest(canonical(bundle.get("intent"))) == custody["intent_sha256"],
            "retained intent mismatch")
    return raw

def run(root, token):
    require(not ACTIVATED, "activation must remain disabled")
    root = Path(root)
    root.mkdir()
    record = inspect_approved(APPROVAL, token, root/"approved")
    rehearsal(root/"offline", token)
    result = dict(mode="authenticated-nonpublishing-rehearsal",
                  candidate_approval=APPROVAL, candidate_files=len(record["files"]),
                  candidate_manifest_sha256=digest(canonical(record)),
                  publication_authorized=False, authoritative_outcome=None,
                  remote_retention="not-proven", independent_custody="not-proven",
                  offline_transaction=json.loads((root/"offline/receipt.json").read_bytes()))
    (root/"receipt.json").write_bytes(canonical(result))
    print(json.dumps(result, indent=2))
    return result

if __name__ == "__main__":
    run(sys.argv[1], os.environ["GH_TOKEN"])
