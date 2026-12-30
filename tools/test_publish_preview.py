import tempfile
import unittest
from pathlib import Path
from publish_preview import assemble, canonical, digest, identity, inventory

class PublicationTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.prod = self.root / "production"
        self.dev = self.root / "development"
        self.out = self.root / "combined"
        for path, value in ((self.prod, b"production"), (self.dev, b"preview")):
            path.mkdir()
            (path / "home.html").write_bytes(value)
            (path / "_static").mkdir()
            (path / "_static" / "a.js").write_bytes(value)
        self.p = identity("a"*40, "1.3.00", inventory(self.prod))
        self.d = identity("b"*40, "1.3.07.07.02", inventory(self.dev))
        self.pa = digest(canonical(self.p))
        self.da = digest(canonical(self.d))

    def run_assembly(self):
        return assemble(self.prod, self.p, self.pa, self.dev, self.d, self.da, self.out)

    def test_preview_preserves_production(self):
        self.run_assembly()
        self.assertEqual(inventory(self.prod), self.p["files"])
        self.assertEqual(inventory(self.out / "preview"), self.d["files"])
        for name, value in self.p["files"].items():
            self.assertEqual(digest((self.out / name).read_bytes()), value)

    def test_production_update_preserves_preview(self):
        (self.prod / "home.html").write_bytes(b"new production")
        self.p = identity("c"*40, "1.4.00", inventory(self.prod))
        self.pa = digest(canonical(self.p))
        self.run_assembly()
        self.assertEqual(inventory(self.out / "preview"), self.d["files"])

    def test_tampered_production(self):
        (self.prod / "home.html").write_bytes(b"bad")
        with self.assertRaises(ValueError):
            self.run_assembly()
        self.assertFalse(self.out.exists())

    def test_untrusted_preview(self):
        self.da = "0"*64
        with self.assertRaises(ValueError):
            self.run_assembly()

    def test_missing_production(self):
        (self.prod / "home.html").unlink()
        with self.assertRaises(ValueError):
            self.run_assembly()

    def test_reserved_path(self):
        (self.prod / "preview").mkdir()
        (self.prod / "preview" / "home.html").write_text("collision")
        self.p = identity("a"*40, "1.3.00", inventory(self.prod))
        self.pa = digest(canonical(self.p))
        with self.assertRaises(ValueError):
            self.run_assembly()

    def test_symlink(self):
        (self.dev / "link").symlink_to(self.prod / "home.html")
        with self.assertRaises(ValueError):
            self.run_assembly()

    def test_existing_output(self):
        self.out.mkdir()
        with self.assertRaises(ValueError):
            self.run_assembly()

if __name__ == "__main__":
    unittest.main()
