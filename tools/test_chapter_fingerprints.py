import tempfile
import unittest
from pathlib import Path
import chapter_fingerprints as f

class ChapterFingerprintTests(unittest.TestCase):
    def test_classification(self):
        self.assertEqual(f.classify("Chapter_4/page.ipynb"), ("chapter","Chapter_4"))
        self.assertEqual(f.classify("_static/moseley-interactive.html"), ("asset_candidate","Chapter_4"))
        self.assertEqual(f.classify("_static/custom.css"), ("component",None))
        self.assertEqual(f.classify("VERSION"), ("global_or_unresolved",None))
        self.assertEqual(f.classify("unknown.js"), ("global_or_unresolved",None))
    def test_rendered(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            with self.assertRaises(ValueError):
                f.rendered(root,"Chapter_4")
            (root/"Chapter_4").mkdir()
            page = root/"Chapter_4/page.html"
            page.write_text("first")
            before = f.rendered(root,"Chapter_4")
            self.assertEqual(before,f.rendered(root,"Chapter_4"))
            page.write_text("second")
            self.assertNotEqual(before,f.rendered(root,"Chapter_4"))
