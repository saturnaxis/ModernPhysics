import unittest
from pathlib import Path
from unittest.mock import Mock
import content_verified_recovery as recovery
from preview_transaction import SnapshotJournal
import activation_runtime as runtime

class RecoveryTests(unittest.TestCase):
    def test_authorization(self):
        approval={"head":recovery.HEAD,"evidence_sha256":recovery.ARCHIVE}
        sha="a"*40
        auth="content-recovery:"+sha+":"+recovery.digest(recovery.canonical(approval))
        recovery.check_authorization(approval,sha,auth)
        for invalid in (None,"",auth+"x"):
            with self.assertRaisesRegex(ValueError,"authorization missing"):
                recovery.check_authorization(approval,sha,invalid)
        with self.assertRaisesRegex(ValueError,"authorization missing"):
            recovery.check_authorization(approval,"b"*40,auth)
    def test_fingerprint_mismatch(self):
        expected={"home.html":"a"}
        good={"path":"home.html","expected":"a","actual":"a","match":True}
        recovery.check_fresh([good],expected)
        for rows in ([],[dict(good,actual="b")],[dict(good,match=False)],[good,good]):
            with self.assertRaisesRegex(ValueError,"fresh live fingerprint mismatch"):
                recovery.check_fresh(rows,expected)
    def test_unapproved_archive(self):
        with self.assertRaisesRegex(ValueError,"unapproved recovery evidence"):
            recovery.proposal(b"wrong",Mock(),Path("."))
    def test_recovered_baseline(self):
        j=Mock()
        j.state.return_value={"status":"content-recovered"}
        j.git.return_value='{"production":{}}'
        self.assertEqual(SnapshotJournal.last_committed(j,"a"*40),("a"*40,{"production":{}}))
    def test_stale_head(self):
        t=Mock()
        t.head.return_value="b"*40
        with self.assertRaisesRegex(ValueError,"stale remote journal"):
            runtime.JournalTransport.append(t,"a"*40,"c"*40)
        t.git.assert_not_called()
    def test_official_workflow_isolation(self):
        p=Path(__file__).resolve().parents[1]/".github/workflows/trusted-preview-publisher.yml"
        s=p.read_text()
        self.assertIn("workflow_dispatch:",s)
        self.assertIn("workflow_run:",s)
        self.assertIn("branches: [development, main]",s)
        self.assertIn("workflow_id == 470545807 && github.event.workflow_run.event == 'push' && github.event.workflow_run.head_branch == 'development'",s)
        self.assertIn("workflow_id == 470545807 && github.event.workflow_run.display_title == 'Publish chapter milestone' && github.event.workflow_run.head_branch == 'main'",s)
        self.assertIn("github.event.workflow_run.head_sha == github.sha",s)
        self.assertIn("github.event.workflow_run.event == 'workflow_dispatch'",s)
        self.assertNotIn("MODERNPHYSICS_AUTHORIZATION",s.split("  publish:",1)[1].split("  reconcile:",1)[0])
        self.assertIn("vars.MODERNPHYSICS_AUTOMATIC_PREVIEW == 'enabled'",s)
        self.assertIn("github.event.workflow_run.conclusion == 'success'",s)
        self.assertNotIn("workflow_run",s.split("  reconcile:",1)[1])
        self.assertEqual(s.count("uses: actions/deploy-pages@v4"),1)
        self.assertLess(s.index("official-prepare"),s.index("uses: actions/deploy-pages@v4"))
        self.assertLess(s.index("uses: actions/deploy-pages@v4"),s.index("official-retain"))
        self.assertIn("MODERNPHYSICS_AUTHORIZATION",s)
if __name__=="__main__":
    unittest.main()
