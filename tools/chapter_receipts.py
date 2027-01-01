"""Offline receipt verification against independently retrieved GitHub evidence.

No trust is derived from a receipt or repository registry itself. The caller
must obtain the run, artifact and protected workflow identity via authenticated
GitHub API access. This module does not issue production receipts.
"""
import json
import re
from chapter_certification import canonical, digest

REPOSITORY = "saturnaxis/ModernPhysics"
WORKFLOW = ".github/workflows/pages.yml"

def verify_receipt(raw, run, artifact, anchor, current, expected_suites):
    """Return false for incomplete or untrusted evidence, including focused runs."""
    try:
        receipt = json.loads(raw)
        if not expected_suites or len({tuple(s) for s in expected_suites}) != len(expected_suites):
            return False
        if not re.fullmatch("[0-9a-f]{40}", anchor["commit"]) or not re.fullmatch("[0-9a-f]{40}", anchor["tree"]):
            return False
        if not re.fullmatch("[0-9a-f]{64}", anchor["receipt_sha256"]):
            return False
        if not (anchor["repository"] == REPOSITORY
                and anchor["workflow"] == WORKFLOW
                and anchor["protected_workflow_verified"] is True
                and run["repository"]["full_name"] == REPOSITORY
                and run["path"] == WORKFLOW
                and run["head_branch"] == "main"
                and run["event"] == "push"
                and run["status"] == "completed"
                and run["conclusion"] == "success"
                and run["head_sha"] == anchor["commit"]
                and run["id"] == anchor["run_id"]
                and run["run_attempt"] == anchor["run_attempt"]
                and artifact["id"] == anchor["artifact_id"]
                and artifact["workflow_run"]["id"] == run["id"]
                and artifact["expired"] is False
                and artifact["digest"] == "sha256:" + anchor["artifact_sha256"]
                and digest(raw) == anchor["receipt_sha256"]):
            return False
        if not (receipt["schema"] == 1 and receipt["repository"] == REPOSITORY
                and receipt["commit"] == anchor["commit"]
                and receipt["tree"] == anchor["tree"]
                and receipt["run_id"] == run["id"]
                and receipt["run_attempt"] == run["run_attempt"]
                and receipt["promotion_eligible"] is True
                and receipt["success"] is True
                and receipt["chapter"] == current["chapter"]
                and receipt["unresolved"] == [] and current["unresolved"] == []
                and receipt["dependency_complete"] is True
                and current["dependency_complete"] is True
                and receipt["rebuild_stable"] is True
                and current["rebuild_stable"] is True
                and receipt["browser_passed"] == expected_suites):
            return False
        for key in ("source_files", "rendered_files", "test_files", "component_files", "runtime_sha256"):
            value = receipt[key]
            if value != current[key] or not value:
                return False
            hashes = [value] if key == "runtime_sha256" else list(value.values())
            if not all(isinstance(h, str) and re.fullmatch("[0-9a-f]{64}", h) for h in hashes):
                return False
        return True
    except (ValueError, TypeError, KeyError, AttributeError):
        return False
