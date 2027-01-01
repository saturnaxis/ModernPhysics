"""Local Git execution only; no GitHub remote or credentials."""
import copy
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import live_retention_rehearsal as live
import run_focused_validation as planner
import run_preflight
import run_browser_suites

class InstallationTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.repo=self.root/"journal.git"
        subprocess.run(["git","init","--bare",str(self.repo)],check=True,capture_output=True)
        tree=subprocess.check_output(["git","--git-dir",str(self.repo),"mktree"],input=b"").decode().strip()
        self.head=subprocess.check_output(["git","--git-dir",str(self.repo),"-c","user.name=Test","-c","user.email=test@invalid","commit-tree",tree],input=b"fixture\n").decode().strip()
        self.intent=dict(mode="nonpublishing-rehearsal",publication_authorized=False,candidate_approval=dict(source="a"*40,run_id=1,attempt=1,artifact_id=2,sha256="b"*64),snapshot_head=self.head,transaction_anchor="c"*64,production_anchor=live.ANCHOR)
        self.env=patch.dict(os.environ,{"GITHUB_REF":"refs/heads/main","GITHUB_EVENT_NAME":"workflow_dispatch"})
        self.env.start()
        self.addCleanup(self.env.stop)
    def prepare(self):
        # Authentication is already covered by accepted hosted native rehearsal.
        # Only this boundary is substituted; Git and filesystem operations are real.
        with patch.object(live,"verify_native",return_value=copy.deepcopy(self.intent)):
            live.prepare_retention(self.root,"unused",3,"d"*64)
        return live.load_custody(self.root/"custody.json")
    def test_dependency_and_exact_plan(self):
        root=Path(__file__).resolve().parents[1]
        m=json.loads((root/"tools/preflight_suites.json").read_text())
        b=json.loads((root/"tools/browser_suites.json").read_text())
        selection,scope=planner.chapter_selection(["unknown"],m,b)
        self.assertEqual(scope,"comprehensive")
        self.assertEqual([len(m["source"]),len(selection["scientific"]),len(selection["rendered"]),len(selection["browser"])],[12,35,13,20])
        planner.plan(selection["scientific"],selection["rendered"],selection["browser"],m,b)
    def test_tag_roundtrip_and_create_only_custody(self):
        c=self.prepare()
        raw=subprocess.check_output(["git","--git-dir",str(self.repo),"cat-file","tag",c["tag_sha"]]).split(b"\n\n",1)[1]
        self.assertEqual(raw,live.canonical(c["intent"]))
        self.assertEqual(live.digest(raw),c["bundle_sha256"])
        self.assertEqual(live.git(self.repo,"rev-parse","refs/tags/"+c["tag"]+"^{}").stdout.strip(),self.head)
        original=(self.root/"custody.json").read_bytes()
        with self.assertRaises((FileExistsError,subprocess.CalledProcessError)):
            self.prepare()
        self.assertEqual((self.root/"custody.json").read_bytes(),original)
    def test_failure_safe_order(self):
        c=self.prepare()
        original=(self.root/"custody.json").read_bytes()
        remote=self.root/"remote.git"
        subprocess.run(["git","init","--bare",str(remote)],check=True,capture_output=True)
        # Real local push followed by injected failure at the first probe.
        real=live.git
        def fail_probe(repo,*args,**kw):
            if args[0]=="update-ref" and "probe-" in args[1]:
                raise RuntimeError("injected post-creation failure")
            return real(repo,*args,**kw)
        with patch.object(live,"URL",str(remote)),patch.object(live,"git",side_effect=fail_probe):
            with self.assertRaisesRegex(RuntimeError,"post-creation"):
                live.retain(self.root)
        self.assertEqual((self.root/"custody.json").read_bytes(),original)
        self.assertEqual(real(remote,"rev-parse","refs/tags/"+c["tag"]).stdout.strip(),c["tag_sha"])
    def test_specific_rejections(self):
        c=self.prepare()
        remote=self.root/"remote.git"
        subprocess.run(["git","init","--bare",str(remote)],check=True,capture_output=True)
        live.git(self.repo,"push",str(remote),"refs/tags/"+c["tag"])
        for field,value,reason in [("bundle_sha256","0"*64,"bundle digest mismatch"),("tag_sha","0"*40,"tag identity mismatch")]:
            altered=dict(c,**{field:value})
            p=self.root/field
            p.write_text(json.dumps(altered))
            with patch.object(live,"URL",str(remote)):
                with self.assertRaisesRegex(live.CustodyError,reason):
                    live.restore(self.root/("recover-"+field),p)
        with self.assertRaisesRegex(live.CustodyError,"missing custody record"):
            live.restore(self.root/"missing-recovery",self.root/"missing")
        bad=copy.deepcopy(c)
        bad["intent"]["candidate_approval"]["run_id"]=True
        with self.assertRaisesRegex(live.CustodyError,"approval identity mismatch"):
            live.validate_custody(bad)
    def test_workflow_custody_gate(self):
        w=(Path(__file__).resolve().parents[1]/"Design/archive/trusted-retention-rehearsal.yml").read_text()
        self.assertFalse((Path(__file__).resolve().parents[1]/".github/workflows/trusted-retention-rehearsal.yml").exists())
        self.assertLess(w.index("prepare-retention "),w.index("name: rehearsal-custody-"))
        self.assertLess(w.index("name: rehearsal-custody-"),w.index("python tools/live_retention_rehearsal.py retain "))
        self.assertIn('test "$rc" = 42',w)
        self.assertNotIn("continue-on-error",w)

if __name__=="__main__":
    unittest.main(verbosity=2)
