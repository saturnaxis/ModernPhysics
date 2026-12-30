import unittest
from bootstrap_evidence import current, artifact, SOURCE, RUN, ARTIFACT, SHA

class EvidenceTests(unittest.TestCase):
    def setUp(self):
        self.p={"build_type":"workflow","status":"built"}
        self.d=[{"id":2,"sha":SOURCE,"ref":"main","environment":"github-pages"}]
        self.s=[{"id":3,"state":"success","environment":"github-pages"}]
        self.n={"status":"succeed"}
    def check(self):
        return current(self.p,self.d,self.s,self.n)
    def test_success(self):
        self.assertEqual(self.check(),2)
    def test_newer_deployment(self):
        self.d.insert(0,{**self.d[0],"id":3,"sha":"0"*40})
        with self.assertRaisesRegex(ValueError,"latest deployment"):
            self.check()
    def test_conflict(self):
        self.s.append({**self.s[0],"id":2,"state":"failure"})
        with self.assertRaisesRegex(ValueError,"conflicting"):
            self.check()
    def test_native_unknown(self):
        self.n["status"]="unknown"
        with self.assertRaisesRegex(ValueError,"native"):
            self.check()
    def test_missing_history(self):
        self.d=[]
        with self.assertRaisesRegex(ValueError,"incomplete"):
            self.check()
    def test_artifact_binding(self):
        a={"id":ARTIFACT,"name":"github-pages","expired":False,"digest":"sha256:"+SHA,"workflow_run":{"id":RUN,"head_sha":SOURCE,"repository_id":487560633,"head_repository_id":487560633}}
        artifact(a,ARTIFACT,RUN,SOURCE,SHA,"github-pages")
        a["digest"]="sha256:"+"0"*64
        with self.assertRaisesRegex(ValueError,"provenance"):
            artifact(a,ARTIFACT,RUN,SOURCE,SHA,"github-pages")

if __name__=="__main__":
    unittest.main()
