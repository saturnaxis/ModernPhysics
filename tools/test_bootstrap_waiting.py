import unittest
from bootstrap_evidence import current, SOURCE
from bootstrap_lifecycle import lifecycle

class WaitingTests(unittest.TestCase):
    def setUp(self):
        self.p={"build_type":"workflow","status":"built"}
        self.d=[{"id":8946264017,"sha":SOURCE,"ref":"main","environment":"github-pages"}]
        self.n={"status":"succeed"}
        # Observed diagnostic-only sequence, newest first; not an authorization receipt.
        self.s=[{"id":i,"state":s,"created_at":"2026-12-30T"+t+"Z","environment":"github-pages"} for i,s,t in [
            (26158083068,"success","00:39:04"),
            (26158068018,"in_progress","00:38:49"),
            (26158066275,"queued","00:38:47"),
            (26158066216,"queued","00:38:47"),
            (26158065388,"waiting","00:38:46")]]
    def test_observed_sequence(self):
        self.assertEqual(current(self.p,self.d,self.s,self.n),8946264017)
        self.assertEqual(lifecycle(self.s).isoformat(),"2026-12-30T00:39:04+00:00")
    def test_current_waiting(self):
        self.s[0]["state"]="waiting"
        with self.assertRaisesRegex(ValueError,"current deployment"): current(self.p,self.d,self.s,self.n)
        with self.assertRaisesRegex(ValueError,"not successful"): lifecycle(self.s)
    def test_waiting_does_not_excuse_failure(self):
        self.s[1]["state"]="failure"
        with self.assertRaisesRegex(ValueError,"conflicting"): current(self.p,self.d,self.s,self.n)
        with self.assertRaisesRegex(ValueError,"retry evidence"): lifecycle(self.s)
    def test_waiting_does_not_excuse_inactive(self):
        self.s[1]["state"]="inactive"
        with self.assertRaisesRegex(ValueError,"conflicting"): current(self.p,self.d,self.s,self.n)
        with self.assertRaisesRegex(ValueError,"inactive"): lifecycle(self.s)
    def test_waiting_timestamp_conflict(self):
        self.s[-1]["created_at"]="2026-12-30T00:40:00Z"
        with self.assertRaisesRegex(ValueError,"timestamp ordering"): lifecycle(self.s)

if __name__=="__main__": unittest.main()
