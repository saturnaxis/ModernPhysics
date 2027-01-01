import io
import tarfile
import tempfile
import unittest
import zipfile
from pathlib import Path
from production_bootstrap import unpack

class BootstrapTests(unittest.TestCase):
    def fixture(self,root,name):
        buf=io.BytesIO()
        with tarfile.open(fileobj=buf,mode="w") as t:
            for path in ("./home.html",name):
                data=b"exact bytes"
                info=tarfile.TarInfo(path)
                info.size=len(data)
                t.addfile(info,io.BytesIO(data))
        archive=root/"archive.zip"
        with zipfile.ZipFile(archive,"w") as z:
            z.writestr("artifact.tar",buf.getvalue())
        return archive
    def test_exact_hidden_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            files=unpack(self.fixture(root,"./.buildinfo"),root/"out")
            self.assertEqual(set(files),{"home.html",".buildinfo"})
            self.assertEqual((root/"out/.buildinfo").read_bytes(),b"exact bytes")
    def test_unsafe_paths(self):
        for name in ("../escape","preview/home.html","./HOME.HTML",".git/config"):
            with self.subTest(name=name),tempfile.TemporaryDirectory() as tmp:
                root=Path(tmp)
                with self.assertRaises(ValueError):
                    unpack(self.fixture(root,name),root/"out")
if __name__=="__main__":
    unittest.main()
