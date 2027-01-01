import unittest
from bootstrap_lifecycle import lifecycle, association, diagnostic
from bootstrap_evidence import SOURCE,RUN
class LifecycleTests(unittest.TestCase):
    def setUp(self):
        self.s=[{"id":2,"state":"success","created_at":"2026-12-30T00:39:00Z","log_url":f"https://github.com/saturnaxis/ModernPhysics/actions/runs/{RUN}"},{"id":1,"state":"in_progress","created_at":"2026-12-30T00:38:00Z"}]
        self.d={"id":42,"sha":SOURCE,"created_at":"2026-12-30T00:37:00Z"}
        self.r={"id":RUN,"run_attempt":1,"run_started_at":"2026-12-30T00:30:00Z","updated_at":"2026-12-30T00:40:00Z"}
        self.n={"status":"succeed"}
    def bind(self):
        return association(self.r,self.d,self.s,self.n,SOURCE,SOURCE,RUN)
    def test_success(self):
        self.assertEqual(self.bind()["generic_id"],42)
    def test_current_failure(self):
        self.s[0]["state"]="failure"
        with self.assertRaisesRegex(ValueError,"not successful"): self.bind()
    def test_inactive(self):
        self.s[1]["state"]="inactive"
        with self.assertRaisesRegex(ValueError,"inactive"): self.bind()
    def test_historical_failure(self):
        self.s[1]["state"]="failure"
        with self.assertRaisesRegex(ValueError,"retry evidence"): self.bind()
    def test_multiple_success(self):
        self.s[1]["state"]="success"
        with self.assertRaisesRegex(ValueError,"multiple success"): self.bind()
    def test_unknown(self):
        self.s[1]["state"]="mystery"
        with self.assertRaisesRegex(ValueError,"unknown"): self.bind()
    def test_time_mismatch(self):
        self.d["created_at"]="2026-12-31T00:00:00Z"
        with self.assertRaisesRegex(ValueError,"outside"): self.bind()
    def test_wrong_run(self):
        self.s[0]["log_url"]="https://github.com/saturnaxis/ModernPhysics/actions/runs/1"
        with self.assertRaisesRegex(ValueError,"association"): self.bind()
    def test_native_mismatch(self):
        self.n["id"]="wrong"
        with self.assertRaisesRegex(ValueError,"identity"): self.bind()
    def test_diagnostic(self):
        self.s[0]["description"]="untrusted text"
        d=diagnostic(self.d,self.s,self.n)
        self.assertFalse(d["accepted"])
        self.assertFalse(d["resolution_authorized"])
        self.assertNotIn("description",d["statuses"][0])
if __name__=="__main__": unittest.main()
