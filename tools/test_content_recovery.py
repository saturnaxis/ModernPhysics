import unittest
from pathlib import Path
from unittest.mock import Mock
import content_verified_recovery as recovery
from preview_transaction import SnapshotJournal
import activation_runtime as runtime

class RecoveryTests(unittest.TestCase):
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
        self.assertNotIn("workflow_run:",s)
        self.assertEqual(s.count("uses: actions/deploy-pages@v4"),1)
        self.assertLess(s.index("official-prepare"),s.index("uses: actions/deploy-pages@v4"))
        self.assertLess(s.index("uses: actions/deploy-pages@v4"),s.index("official-retain"))
        self.assertIn("MODERNPHYSICS_AUTHORIZATION",s)
if __name__=="__main__":
    unittest.main()
