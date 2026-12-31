import unittest
from unittest.mock import patch
from bootstrap_resolution import transport, readback, verify_child, BOOTSTRAP, LIVE_URL
class ResolutionTests(unittest.TestCase):
    def test_live_disabled(self):
        with self.assertRaisesRegex(ValueError,"live resolution disabled"): transport(None,LIVE_URL,"","","",live=True)
    def test_network_rejected(self):
        with self.assertRaisesRegex(ValueError,"local rehearsal"): transport(None,LIVE_URL,"","","")
    def test_missing_anchors(self):
        with self.assertRaisesRegex(ValueError,"independent anchors"): readback(None,None,"","","")
    def test_invalid_child(self):
        with self.assertRaisesRegex(ValueError,"invalid child"): verify_child(None,"",{})
    @patch("bootstrap_resolution.remote_refs",return_value={})
    def test_stale(self, mock):
        with self.assertRaisesRegex(ValueError,"stale head"): transport(None,"/tmp","1"*40,"2"*40,"3"*64)
    @patch("bootstrap_resolution.remote_refs",return_value={"refs/heads/pages-snapshots":BOOTSTRAP})
    def test_recovery_pending(self,mock):
        with self.assertRaisesRegex(ValueError,"remote refs mismatch"): readback(None,None,"1"*40,"2"*40,"3"*64)
if __name__=="__main__": unittest.main()
