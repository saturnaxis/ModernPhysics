import copy
import unittest
from chapter_certification import canonical, digest
from chapter_receipts import verify_receipt, REPOSITORY, WORKFLOW

class ChapterReceiptTests(unittest.TestCase):
    def test_receipt(self):
        suites = [["tools/test.py"]]
        current = dict(chapter="Chapter_4", unresolved=[], dependency_complete=True, rebuild_stable=True,
                       runtime_sha256="a"*64)
        for key in ("source_files","rendered_files","test_files","component_files"):
            current[key] = {"file":"b"*64}
        receipt = dict(current, schema=1, repository=REPOSITORY, commit="c"*40, tree="d"*40,
                       run_id=1, run_attempt=1, promotion_eligible=True, success=True, browser_passed=suites)
        run = dict(repository={"full_name":REPOSITORY}, path=WORKFLOW, head_branch="main",
                   event="push", status="completed", conclusion="success", head_sha="c"*40, id=1, run_attempt=1)
        artifact = dict(id=2, workflow_run={"id":1}, expired=False, digest="sha256:"+"e"*64)
        anchor = dict(repository=REPOSITORY, workflow=WORKFLOW, protected_workflow_verified=True,
                      commit="c"*40, tree="d"*40, run_id=1, run_attempt=1, artifact_id=2, artifact_sha256="e"*64)
        def check(rec, cur=current, hosted=run, art=artifact, trust=anchor):
            raw = canonical(rec)
            return verify_receipt(raw, hosted, art, dict(trust, receipt_sha256=digest(raw)), cur, suites)
        self.assertTrue(check(receipt))
        for key, value in (("promotion_eligible",False),("unresolved",["unknown"]),
                           ("browser_passed",[]),("rebuild_stable",False),("tree","f"*40),
                           ("source_files",{"file":"f"*64})):
            self.assertFalse(check(dict(receipt, **{key:value})))
        self.assertFalse(check(receipt, hosted=dict(run,path=".github/workflows/focused-development.yml")))
        self.assertFalse(check(receipt, art=dict(artifact,expired=True)))
        self.assertFalse(check(receipt, trust=dict(anchor,protected_workflow_verified=False)))
        self.assertFalse(verify_receipt(canonical(receipt)+b" ",run,artifact,
                         dict(anchor,receipt_sha256=digest(canonical(receipt))),current,suites))
