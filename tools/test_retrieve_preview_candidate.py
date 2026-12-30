import unittest
import urllib.error
from unittest.mock import Mock
from retrieve_preview_candidate import retry, validate

class RetrievalTests(unittest.TestCase):
    def test_transient_then_success(self):
        op = Mock(side_effect=[urllib.error.HTTPError("url",404,"missing",{},None), "ok"])
        sleep = Mock()
        self.assertEqual(retry(op,sleep),"ok")
        sleep.assert_called_once_with(2)

    def test_missing_exhausts(self):
        op = Mock(side_effect=urllib.error.HTTPError("url",404,"missing",{},None))
        with self.assertRaises(RuntimeError):
            retry(op,Mock())
        self.assertEqual(op.call_count,6)

    def test_permission_failure_not_retried(self):
        op = Mock(side_effect=urllib.error.HTTPError("url",403,"denied",{},None))
        with self.assertRaises(RuntimeError):
            retry(op,Mock())
        self.assertEqual(op.call_count,1)

    def test_identity_and_digest(self):
        digest = "a"*64
        source = "b"*40
        branch = "development/focused/chapter04-validation"
        art = dict(id=1,expired=False,name="preview-candidate-2-3",
                   digest="sha256:"+digest,workflow_run=dict(id=2,
                   repository_id=487560633,head_repository_id=487560633,
                   head_sha=source,head_branch=branch))
        validate(art,1,2,3,source,branch,digest)
        for field,value in [("id",9),("digest","sha256:"+"c"*64),
                            ("expired",True),("name","wrong")]:
            with self.subTest(field=field), self.assertRaises(ValueError):
                validate(dict(art,**{field:value}),1,2,3,source,branch,digest)

if __name__ == "__main__":
    unittest.main()
