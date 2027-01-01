import json
import shutil
import subprocess
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from preview_transaction import SnapshotJournal, ZERO, validate_coverage, inspect_candidate
from preview_integration import prepare_snapshot, decorate
from publish_preview import identity, inventory, canonical, digest
from verify_preview_roundtrip import check
from run_focused_validation import plan

ROOT = Path(__file__).parent
MANIFESTS = json.loads((ROOT/"preflight_suites.json").read_text())
BROWSERS = json.loads((ROOT/"browser_suites.json").read_text())
SOURCE = "b"*40

class JournalTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.repo = self.root/"snapshots.git"
        subprocess.run(["git","init","--bare","-q",str(self.repo)],check=True)
        self.journal = SnapshotJournal(self.repo)
        self.p, self.d = self.root/"production", self.root/"preview"
        for path in (self.p,self.d):
            path.mkdir()
            (path/"home.html").write_text(path.name)
            (path/".buildinfo").write_text(path.name+" metadata")
        self.tx = self.root/"tx"
        p = identity("a"*40,"1.3.00",inventory(self.p))
        d = identity(SOURCE,"1.3.07.07.04",inventory(self.d))
        self.anchor = prepare_snapshot(self.tx,self.p,p,digest(canonical(p)),self.d,d,digest(canonical(d)))

    def pending(self):
        return self.journal.prepare(ZERO,self.tx,self.anchor)

    def test_persist_reopen_and_commit(self):
        head = self.pending()
        journal = SnapshotJournal(self.repo)
        self.assertEqual(journal.head(),head)
        self.assertEqual(journal.git("show",head+":site/home.html"),"production")
        self.assertEqual(journal.git("show",head+":site/preview/.buildinfo"),"preview metadata")
        after = journal.reconcile(head,self.tx,self.anchor,{"anchor":self.anchor,"status":"success","deployment_id":"123"})
        self.assertEqual(journal.state(after)["status"],"committed")
        self.assertEqual(journal.git("rev-parse",after+"^"),head)
        self.assertEqual(journal.last_committed(after)[0],after)
        self.assertIsNone(journal.last_committed(head))

    def test_pending_and_stale_rejected(self):
        head = self.pending()
        for previous in (ZERO,head):
            with self.assertRaises(ValueError):
                self.journal.prepare(previous,self.tx,self.anchor)
        self.assertEqual(self.journal.head(),head)

    def test_unknown_outcomes_leave_pending(self):
        head = self.pending()
        for outcome in (None, {"anchor":"bad","status":"success","deployment_id":"12"},
                        {"anchor":self.anchor,"status":"success"}, {"anchor":self.anchor,"status":"pending","deployment_id":"12"}):
            with self.assertRaises(ValueError): self.journal.reconcile(head,self.tx,self.anchor,outcome)
        self.assertEqual(self.journal.head(),head)

    def test_explicit_failure_retained(self):
        head = self.pending()
        after = self.journal.reconcile(head,self.tx,self.anchor,{"anchor":self.anchor,"status":"failure","deployment_id":"123"})
        self.assertEqual(self.journal.state(after)["status"],"failed")
        self.assertNotEqual(after,head)
        self.assertIsNone(self.journal.last_committed(after))

    def test_tamper_rejected(self):
        head = self.pending()
        (self.tx/"site/home.html").write_text("tamper")
        with self.assertRaises(ValueError):
            self.journal.reconcile(head,self.tx,self.anchor,{"anchor":self.anchor,"status":"success","deployment_id":"123"})
        self.assertEqual(self.journal.head(),head)

    def test_roundtrip_hidden_and_tamper(self):
        a,b = self.root/"a",self.root/"b"
        a.mkdir(); shutil.copytree(self.d,a/"html")
        (a/"manifest.json").write_bytes(canonical(identity(SOURCE,"1.3.07.07.04",inventory(self.d))))
        (a/"validation.json").write_text("{}")
        shutil.copytree(a,b)
        check(a,b)
        (b/"html/.buildinfo").unlink()
        with self.assertRaises(ValueError): check(a,b)

class CoverageTests(unittest.TestCase):
    def report(self):
        selected = plan(list(range(1,36)),list(range(1,14)),list(range(1,21)),MANIFESTS,BROWSERS)
        return dict(mode="focused",status="passed",success=True,promotion_eligible=False,
                    commit=SOURCE,final_provenance=dict(commit=SOURCE,clean=True),plan=selected,
                    stages=[dict(name=n,status="passed") for n in ("source","scientific","clean","build","thebe","rendered","browser")])

    def test_bootstrap_full(self):
        validate_coverage(self.report(),SOURCE,MANIFESTS,BROWSERS)

    def test_same_count_wrong_command_rejected(self):
        r=self.report(); r["plan"]["browser"]=[["wrong"]]+BROWSERS[1:]
        with self.assertRaises(ValueError): validate_coverage(r,SOURCE,MANIFESTS,BROWSERS)

    def test_cumulative_changes_not_just_last_push(self):
        r=self.report(); r["plan"]["browser"]=[BROWSERS[3],BROWSERS[16]]
        with patch("preview_transaction.cumulative_paths",return_value=["_static/rutherford-interactive.html"]):
            validate_coverage(r,SOURCE,MANIFESTS,BROWSERS,"repo","a"*40)
        with patch("preview_transaction.cumulative_paths",return_value=["_static/rutherford-interactive.html","_static/moseley-interactive.html"]):
            with self.assertRaises(ValueError): validate_coverage(r,SOURCE,MANIFESTS,BROWSERS,"repo","a"*40)
        with self.assertRaises(ValueError): validate_coverage(r,SOURCE,MANIFESTS,BROWSERS)

    def test_promotion_and_dirty_rejected(self):
        for key,value in (("promotion_eligible",True),("final_provenance",dict(commit=SOURCE,clean=False))):
            r=self.report(); r[key]=value
            with self.assertRaises(ValueError): validate_coverage(r,SOURCE,MANIFESTS,BROWSERS)

    def test_authenticated_candidate_inspection(self):
        with tempfile.TemporaryDirectory() as tmp:
            work=Path(tmp)/"inspect"
            record=identity(SOURCE,"1.3.07.07.04",{"home.html":digest(b"preview")})
            def download(run,artifact,source,workflow,token,archive):
                self.assertEqual((run,artifact,source,workflow,token),(1,2,SOURCE,473762533,"token"))
                with zipfile.ZipFile(archive,"w") as z:
                    z.writestr("html/home.html",b"preview")
                    z.writestr("manifest.json",canonical(record))
                    z.writestr("validation.json",canonical(self.report()))
                return digest(archive.read_bytes())
            with patch("trusted_preview.retrieve",side_effect=download):
                result=inspect_candidate(1,2,SOURCE,"token",work,MANIFESTS,BROWSERS)
            self.assertEqual(result["record"],record)

    def test_rewrite_urls_not_external(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/"home.html"
            p.write_text('<html><head></head><body><video poster="https://saturnaxis.github.io/ModernPhysics/a.png"><source src=/ModernPhysics/v.mp4></video><a href="https://example.org/ModernPhysics/x">x</a></body></html>')
            decorate(Path(tmp),SOURCE,"1.3.07.07.04")
            s=p.read_text()
            self.assertIn('poster="/ModernPhysics/preview/a.png"',s)
            self.assertIn('src=/ModernPhysics/preview/v.mp4',s)
            self.assertIn('https://example.org/ModernPhysics/x',s)
            self.assertIn('href="/ModernPhysics/home.html"',s)

if __name__=="__main__": unittest.main()
