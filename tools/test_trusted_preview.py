import tempfile
import unittest
import zipfile
from pathlib import Path
from trusted_preview import extract, cumulative_paths
class TrustedTests(unittest.TestCase):
    def test_invalid_base(self):
        self.assertIsNone(cumulative_paths(".",None,"a"*40))
    def test_traversal(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.zip"
            with zipfile.ZipFile(p,"w") as z: z.writestr("../bad","x")
            with self.assertRaises(ValueError): extract(p,Path(t)/"out")
    def test_unexpected_file(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"bad.zip"
            with zipfile.ZipFile(p,"w") as z: z.writestr("script.py","x")
            with self.assertRaises(ValueError): extract(p,Path(t)/"out")
if __name__=="__main__": unittest.main()
