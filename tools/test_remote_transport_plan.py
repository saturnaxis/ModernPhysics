import unittest
from remote_transport_plan import refs, atomic_plan, classify
class PlanTests(unittest.TestCase):
    def test_exact_leases(self):
        b,t=refs("success")
        p=atomic_plan("success","a"*40,"b"*40,"c"*40)
        self.assertIn("--atomic",p)
        self.assertIn("--force-with-lease="+b+":"+"a"*40,p)
        self.assertIn("--force-with-lease="+t+":",p)
        self.assertNotIn("refs/heads/pages-snapshots"," ".join(p))
    def test_cases_disjoint(self):
        self.assertEqual(len({r for c in ("success","stale","existing","partial") for r in refs(c)}),8)
    def test_invalid(self):
        for c in ("main","../main","pages-snapshots"):
            with self.assertRaises(ValueError): refs(c)
        with self.assertRaises(ValueError): atomic_plan("success","bad","b"*40,"c"*40)
    def test_classification(self):
        b,t=refs("partial")
        before={b:"a"*40}; after={b:"b"*40,t:"c"*40}
        self.assertEqual(classify("partial",before,before,after),"original-observed")
        self.assertEqual(classify("partial",after,before,after),"proposed-observed-requires-fresh-readback")
        self.assertEqual(classify("partial",{b:"b"*40},before,after),"conflicting-or-partial")
if __name__=="__main__": unittest.main()
