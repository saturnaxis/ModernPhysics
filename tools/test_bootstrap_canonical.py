import unittest, tempfile, zipfile, json
from pathlib import Path
from bootstrap_evidence import history, recover_original, recheck, digest, REPO
from test_bootstrap_pagination import PATH, rows, link

class CanonicalTests(unittest.TestCase):
    def pages(self,*pages,path=PATH):
        it=iter(pages)
        return history(path,"unused",lambda p,t:next(it))
    def test_id_alias(self):
        self.assertEqual(len(self.pages((rows(1,100),link(2).replace("/repos/"+REPO,"/repositories/487560633"),100),(rows(101,1),None,10))),101)
    def test_wrong_id(self):
        with self.assertRaisesRegex(ValueError,"endpoint mismatch"):
            self.pages((rows(1,100),link(2).replace("/repos/"+REPO,"/repositories/1"),100))
    def test_status_alias(self):
        p="/deployments/42/statuses?per_page=100"
        l='<https://api.github.com/repositories/487560633'+p+'&page=2>; rel="next"'
        self.assertEqual(len(self.pages((rows(1,100),l,100),(rows(101,1),None,10),path=p)),101)
    def test_terminal_probe(self):
        self.assertEqual(len(self.pages((rows(1,100),None,100),([],None,2))),100)
    def test_hidden_continuation(self):
        with self.assertRaisesRegex(ValueError,"unadvertised"):
            self.pages((rows(1,100),None,100),(rows(101,1),None,10))
    def test_relation(self):
        with self.assertRaisesRegex(ValueError,"relation mismatch"):
            self.pages((rows(1,100),link(2,"first"),100))
    def test_recovery_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp); raw=b"exact original archive fixture"
            with zipfile.ZipFile(p/"retained.zip","w") as z:
                z.writestr("production.zip",raw); z.writestr("manifest.json",'{"fixture":true}')
            self.assertEqual(recover_original(p,"retained-original-expired",digest(raw)),{"fixture":True})
            self.assertEqual((p/"original.zip").read_bytes(),raw)
            with self.assertRaisesRegex(ValueError,"digest mismatch"):
                recover_original(p,"retained-original-expired","0"*64)
    def test_changing_history(self):
        with self.assertRaisesRegex(ValueError,"changed"):
            recheck(lambda p: {}, "unused", {}, [{"id":1}], [], {}, 1, lambda p,t:[{"id":2}])
    def test_stable_history(self):
        recheck(lambda p:{}, "unused", {}, [{"id":1}], [], {}, 1, lambda p,t: [{"id":1}] if p==PATH else [])
if __name__=="__main__":
    unittest.main()
