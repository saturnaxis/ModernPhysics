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
