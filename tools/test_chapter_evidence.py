import io
import unittest
import zipfile
from chapter_certification import canonical,digest
from chapter_evidence import extract_receipt,strict_receipt

class ChapterEvidenceTests(unittest.TestCase):
    def test_archive(self):
        receipt = dict(schema=1,repository="saturnaxis/ModernPhysics",commit="a"*40,tree="b"*40,
                       run_id=1,run_attempt=1,promotion_eligible=True,success=True,chapter="Chapter_4",
                       unresolved=[],dependency_complete=True,rebuild_stable=True,
                       browser_passed=[["tools/test.py"]],runtime_sha256="c"*64)
        for key in ("source_files","rendered_files","test_files","component_files"):
            receipt[key] = {"file":"d"*64}
        raw = canonical(receipt)
        def archive(extra=None):
            stream = io.BytesIO()
            with zipfile.ZipFile(stream,"w") as z:
                z.writestr("receipt.json",raw)
                if extra:
                    z.writestr(extra,b"bad")
            return stream.getvalue()
        data = archive()
        self.assertEqual(extract_receipt(data,"sha256:"+digest(data)),raw)
        with self.assertRaises(ValueError):
            extract_receipt(data,"sha256:"+"0"*64)
        for name in ("../escape","Receipt.json","/absolute"):
            data = archive(name)
            with self.assertRaises(ValueError):
                extract_receipt(data,"sha256:"+digest(data))
        for bad in (dict(receipt,schema=True),dict(receipt,extra=1),dict(receipt,unresolved=["unknown"])):
            with self.assertRaises(ValueError):
                strict_receipt(canonical(bad))
        with self.assertRaises(ValueError):
            strict_receipt(raw[:-1]+b',"schema":1}')

    def test_retrieval(self):
        import json
        import urllib.error
        from unittest.mock import patch, MagicMock
        from chapter_evidence import retrieve
        from chapter_receipts import REPOSITORY, WORKFLOW
        current = dict(chapter="Chapter_4",unresolved=[],dependency_complete=True,rebuild_stable=True,runtime_sha256="c"*64)
        for key in ("source_files","rendered_files","test_files","component_files"):
            current[key] = {"file":"d"*64}
        suites = [["tools/test.py"]]
        receipt = dict(current,schema=1,repository=REPOSITORY,commit="a"*40,tree="b"*40,run_id=1,run_attempt=1,promotion_eligible=True,success=True,browser_passed=suites)
        stream = io.BytesIO()
        with zipfile.ZipFile(stream,"w") as z:
            z.writestr("receipt.json",canonical(receipt))
        archive = stream.getvalue()
        run = dict(repository={"full_name":REPOSITORY},path=WORKFLOW,head_branch="main",event="push",status="completed",conclusion="success",head_sha="a"*40,id=1,run_attempt=1)
        artifact = dict(id=2,workflow_run={"id":1},expired=False,digest="sha256:"+digest(archive))
        def exercise(host, hosted=run):
            def open_request(req,timeout):
                if isinstance(req,str):
                    self.assertEqual(req,host)
                    payload = archive
                else:
                    self.assertEqual(req.get_header("Authorization"),"Bearer test-token")
                    url = req.full_url
                    if url.endswith("/zip"):
                        raise urllib.error.HTTPError(url,302,"redirect",{"Location":host},None)
                    if "/actions/runs/" in url:
                        value = hosted
                    elif "/actions/artifacts/" in url:
                        value = artifact
                    elif "/git/commits/" in url:
                        value = {"tree":{"sha":"b"*40}}
                    else:
                        value = {"sha":"e"*40}
                    payload = json.dumps(value).encode()
                response = MagicMock()
                response.__enter__.return_value.read.return_value = payload
                return response
            with patch("chapter_evidence.urllib.request.build_opener") as factory:
                factory.return_value.open.side_effect = open_request
                return retrieve(1,2,"test-token","e"*40,current,suites)
        self.assertTrue(exercise("https://example.blob.core.windows.net/archive"))
        self.assertFalse(exercise("https://example.blob.core.windows.net/archive",dict(run,head_branch="other")))
        with self.assertRaises(ValueError):
            exercise("https://example.org/archive")
