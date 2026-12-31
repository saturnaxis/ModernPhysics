import unittest
from bootstrap_abandonment import decode, proposal, BOOTSTRAP
class Rejections(unittest.TestCase):
    def test_missing(self):
        with self.assertRaisesRegex(ValueError,"digest mismatch"): decode(b"")
    def test_altered(self):
        with self.assertRaisesRegex(ValueError,"digest mismatch"): decode(b'{"mode":"bootstrap-evidence-only"}')
    def test_wrong_type(self):
        with self.assertRaisesRegex(ValueError,"digest mismatch"): decode(None)
    def test_unauthorized(self):
        with self.assertRaisesRegex(ValueError,"explicit rehearsal"): proposal(None,BOOTSTRAP,b"", "success")
    def test_stale(self):
        with self.assertRaisesRegex(ValueError,"stale"): proposal(None,"0"*40,b"","administrative-abandonment-rehearsal")
    def test_changed_head(self):
        class Journal:
            def head(self): return "0"*40
        with self.assertRaisesRegex(ValueError,"stale"): proposal(Journal(),BOOTSTRAP,b"","administrative-abandonment-rehearsal")
if __name__=="__main__": unittest.main()
