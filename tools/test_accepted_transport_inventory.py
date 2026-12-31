import unittest
from bootstrap_operational import ACCEPTED_TAGS, ACCEPTED_REHEARSAL_HEADS, verify_inventory
from protected_remote_rehearsal import run
class InventoryTests(unittest.TestCase):
    def test_exact(self):
        for expected in (ACCEPTED_TAGS, ACCEPTED_REHEARSAL_HEADS):
            verify_inventory([dict(ref=k,object=dict(sha=v)) for k,v in expected.items()],expected)
    def test_reject_changes(self):
        for expected in (ACCEPTED_TAGS, ACCEPTED_REHEARSAL_HEADS):
            rows=[dict(ref=k,object=dict(sha=v)) for k,v in expected.items()]
            for bad in (rows[:-1],rows+[rows[0]],rows+[dict(ref="unknown",object=dict(sha="a"*40))], [dict(ref=rows[0]["ref"],object=dict(sha="0"*40))]+rows[1:]):
                with self.assertRaises(ValueError): verify_inventory(bad,expected)
    def test_closed(self):
        with self.assertRaisesRegex(ValueError,"closed by author acceptance"): run()
if __name__=="__main__": unittest.main()
