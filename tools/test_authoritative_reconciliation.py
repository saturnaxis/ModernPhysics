import copy
import unittest
from unittest.mock import patch
from publish_preview import canonical, digest
import authoritative_reconciliation as policy

class Journal:
    def __init__(self):
        self.record={"production":{"files":{str(i):"a"*64 for i in range(325)}}}
        self.record["site"]=dict(self.record["production"]["files"])
        self.anchor=digest(canonical(self.record))
        self.current="a"*40
    def head(self): return self.current
    def state(self, head): return {"status":"pending","anchor":self.anchor}
    def git(self,*args): return canonical(self.record).decode()

class Tests(unittest.TestCase):
    def setUp(self):
        self.j=Journal()
        self.anchor=patch.object(policy,"PRODUCTION_ANCHOR",digest(canonical(self.j.record["production"])))
        self.anchor.start()
        self.addCleanup(self.anchor.stop)
        self.intent=dict(mode="trusted-publication-intent",synthetic=False,repository=policy.REPO,
                         snapshot_head=self.j.current,anchor=self.j.anchor,run_id=1,run_attempt=1,
                         artifact_id=2,deployment_id=3,artifact_sha256="b"*64)
        self.obs=dict(self.intent,mode="authenticated-pages-observation",status="success",terminal=True,conflicting=False)
    def assess(self): return policy.assess(self.j,"a"*40,self.intent,self.obs)
    def test_success_proposal(self):
        result=self.assess()
        self.assertEqual(result["status"],"success")
        self.assertIsNone(result["authoritative_outcome"])
        self.assertFalse(result["publication_authorized"])
    def test_failure_proposal(self):
        self.obs["status"]="failure"
        self.assertEqual(self.assess()["status"],"failure")
    def test_rejections(self):
        for key,value in (("synthetic",True),("mode","offline-rehearsal"),("repository","other"),
                          ("snapshot_head","c"*40),("anchor","c"*64),("run_id",9),("run_attempt",2),
                          ("artifact_id",9),("deployment_id",9),("artifact_sha256","c"*64),
                          ("status","pending"),("terminal",False),("conflicting",True)):
            with self.subTest(key=key):
                old=self.obs[key]
                self.obs[key]=value
                with self.assertRaises(ValueError): self.assess()
                self.obs[key]=old
    def test_stale(self):
        self.j.current="c"*40
        with self.assertRaises(ValueError): self.assess()
    def test_missing(self):
        self.obs=None
        with self.assertRaises(ValueError): self.assess()
    def test_production_tamper(self):
        self.j.record["site"]["0"]="c"*64
        self.j.anchor=digest(canonical(self.j.record))
        with self.assertRaises(ValueError): self.assess()

if __name__=="__main__": unittest.main()
