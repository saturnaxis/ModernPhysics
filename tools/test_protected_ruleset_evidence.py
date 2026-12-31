import unittest, copy
from protected_remote_rehearsal import ADMIN_EVIDENCE, compare_rules
class EvidenceTests(unittest.TestCase):
    def test_visible(self):
        for a in ADMIN_EVIDENCE: compare_rules(copy.deepcopy(a),a)
    def test_omitted(self):
        for a in ADMIN_EVIDENCE:
            r=copy.deepcopy(a); del r["bypass_actors"]; compare_rules(r,a)
    def test_mismatch(self):
        a=ADMIN_EVIDENCE[0]
        for key,value in [("bypass_actors",[{"actor_id":1}]),("enforcement","disabled"),("rules",[]),("conditions",{}),("id",0)]:
            r=copy.deepcopy(a); r[key]=value
            with self.assertRaises(ValueError): compare_rules(r,a)
    def test_unapproved(self):
        a=copy.deepcopy(ADMIN_EVIDENCE[0]); a["bypass_actors"]=[{}]
        with self.assertRaises(ValueError): compare_rules(a,a)
if __name__=="__main__": unittest.main()
