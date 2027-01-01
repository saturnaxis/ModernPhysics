import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import performance_acceptance as a
import prepush_validation as p


class PerformanceAcceptance(unittest.TestCase):
    def setUp(self):
        self.head="a"*40
        self.env={"GITHUB_ACTIONS":"true","GITHUB_REPOSITORY":a.REPOSITORY,
                  "GITHUB_REF":a.BRANCH,"GITHUB_EVENT_NAME":"push","GITHUB_SHA":self.head,
                  "GITHUB_WORKFLOW_REF":f"{a.REPOSITORY}/{a.WORKFLOW}@{a.BRANCH}"}
        self.warm=dict(commit=self.head,tree="b"*40,success=True,build_mode="incremental",
                       executed=dict(source=12,scientific=35,rendered=13,browser=1),
                       seconds=dict(build=10,browser=5),wall_seconds=40)
        self.cold=dict(commit=self.head,tree="b"*40,success=True,build_mode="cold-comprehensive-build",
                       executed=dict(source=12,scientific=35,rendered=13,browser=20),
                       seconds=dict(build=100,browser=50),wall_seconds=200)

    def test_guard(self):
        a.guard(self.env,self.head)
        with self.assertRaisesRegex(ValueError,"retired"):
            a.benchmark(p.ROOT, None)

    def test_guard_negative(self):
        for key,value in (("GITHUB_REF","refs/heads/development"),("GITHUB_EVENT_NAME","workflow_dispatch"),
                          ("GITHUB_SHA","c"*40),("GITHUB_WORKFLOW_REF","other"),("GITHUB_ACTIONS","false")):
            with self.subTest(key=key),self.assertRaises(ValueError):
                a.guard(dict(self.env,**{key:value}),self.head)

    def test_local_executor_still_rejects_hosted(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(p.os.environ,{"GITHUB_ACTIONS":"true"}):
            with self.assertRaisesRegex(ValueError,"local nondeploying execution only"):
                p.execute(p.ROOT,self.head,b"invalid",Path(temp)/"output")

    def test_measured_comparison(self):
        r=a.compare(self.warm,self.cold)
        self.assertEqual(r["build"]["saved_percent"],90)
        self.assertEqual(r["validation"]["saved_seconds"],160)
        self.assertEqual(r["validation"]["saved_percent"],80)

    def test_reject_mismatched_commit_and_tree(self):
        for key in ("commit","tree"):
            with self.subTest(key=key),self.assertRaises(ValueError):
                a.compare(self.warm,dict(self.cold,**{key:"c"*40}))

    def test_reject_failed_or_unmeasured(self):
        for change in (dict(success=False),dict(wall_seconds=0),dict(build_mode="incremental")):
            with self.subTest(change=change),self.assertRaises(ValueError):
                a.compare(self.warm,dict(self.cold,**change))

    def test_reject_incomplete_comprehensive(self):
        cold=copy.deepcopy(self.cold)
        cold["executed"]["browser"]=19
        with self.assertRaises(ValueError):
            a.compare(self.warm,cold)

    def test_reject_missing_nonbrowser_stage(self):
        warm=copy.deepcopy(self.warm)
        warm["executed"]["scientific"]=34
        with self.assertRaises(ValueError):
            a.compare(warm,self.cold)

    def test_full_inventory(self):
        pruned={"commands":{},"mode":"chapter-local"}
        result=a.full_plan(pruned,p.ROOT)
        self.assertEqual(sum(len(result["commands"][key]) for key in a.KEYS),80)
        self.assertEqual(result["commands"]["browser"],p.focused.FOCUSED_BROWSER_INVENTORY)
        self.assertEqual(result["mode"],"comprehensive")
        self.assertEqual(pruned["commands"],{})

    def test_summary_validation(self):
        with tempfile.TemporaryDirectory() as temp:
            folder=Path(temp)
            commands=[["tools/test.py"]]
            records=[dict(index=1,suite=commands[0],exit_code=0)]
            (folder/"metrics.json").write_text(json.dumps(dict(expected=1,executed=1,success=True)))
            file=folder/"summary.json"
            file.write_text(json.dumps(records))
            self.assertEqual(a.verify_results(folder,commands,True),1)
            for invalid in ([],[dict(records[0],exit_code=False)],[dict(records[0],suite=["wrong"])]):
                file.write_text(json.dumps(invalid))
                with self.assertRaises(ValueError):
                    a.verify_results(folder,commands,True)

    def test_rendered_marker(self):
        with tempfile.TemporaryDirectory() as temp:
            root=Path(temp)
            path=root/"_build/html/Chapter_4/structure-of-the-atom.html"
            path.parent.mkdir(parents=True)
            path.write_text("stale output")
            with self.assertRaises(ValueError):
                a.verify_rendered(root,4)
            path.write_text(a.MARKER)
            a.verify_rendered(root,4)

    def test_workflow_is_nonpublishing(self):
        text=(p.ROOT/"Design/archive/performance-acceptance.yml").read_text()
        self.assertIn("branches: ['performance-acceptance/v1.3.09.06']",text)
        self.assertIn("contents: read",text)
        self.assertIn("persist-credentials: false",text)
        for forbidden in ("pages: write","id-token: write","deploy-pages","upload-pages-artifact","workflow_dispatch"):
            self.assertNotIn(forbidden,text)


if __name__=="__main__":
    unittest.main()
