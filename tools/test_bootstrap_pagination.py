import unittest
from bootstrap_evidence import history, REPO, artifact, ARTIFACT, RUN, SOURCE, SHA
PATH="/deployments?environment=github-pages&per_page=100"
def link(page, rel="next", host="api.github.com"):
    return f'<https://{host}/repos/{REPO}{PATH}&page={page}>; rel="{rel}"'
def rows(start,count):
    return [{"id":i} for i in range(start,start+count)]
class PaginationTests(unittest.TestCase):
    def run_pages(self,*pages):
        it=iter(pages)
        return history(PATH,"unused",lambda p,t:next(it))
    def test_two_pages(self):
        self.assertEqual(len(self.run_pages((rows(1,100),link(2),100),(rows(101,2),None,20))),102)
    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,"duplicate"):
            self.run_pages((rows(1,100),link(2),100),(rows(100,2),None,20))
    def test_loop(self):
        with self.assertRaisesRegex(ValueError,"gap or loop"):
            self.run_pages((rows(1,100),link(1),100))
    def test_foreign_host(self):
        with self.assertRaisesRegex(ValueError,"endpoint"):
            self.run_pages((rows(1,100),link(2,host="example.org"),100))
    def test_missing_page(self):
        with self.assertRaisesRegex(ValueError,"missing"):
            self.run_pages((rows(1,100),link(2)+", "+link(3,"last"),100),(rows(101,2),None,20))
    def test_short_intermediate(self):
        with self.assertRaisesRegex(ValueError,"gap"):
            self.run_pages((rows(1,2),link(2),100))
    def test_expired_metadata(self):
        a={"id":ARTIFACT,"name":"github-pages","expired":True,"digest":"sha256:"+SHA,"workflow_run":{"id":RUN,"head_sha":SOURCE,"repository_id":487560633,"head_repository_id":487560633}}
        artifact(a,ARTIFACT,RUN,SOURCE,SHA,"github-pages",True)
        a["digest"]="sha256:"+"0"*64
        with self.assertRaisesRegex(ValueError,"provenance"):
            artifact(a,ARTIFACT,RUN,SOURCE,SHA,"github-pages",True)
if __name__=="__main__":
    unittest.main()
