"""Regression cases for rendered interactive fallback URL rewriting."""
import tempfile
import unittest
from pathlib import Path
from check_local_interactive_link import verify_interactive_link

class LocalLinkTests(unittest.TestCase):
    def test_links(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); page=root/'Chapter_4/page.html'; page.parent.mkdir()
            active=root/'_static/demo.html'; active.parent.mkdir(); active.write_bytes(b'approved')
            copy=root/'_downloads/hash/demo.html'; copy.parent.mkdir(parents=True); copy.write_bytes(b'approved')
            wrong=root/'_downloads/wrong/demo.html'; wrong.parent.mkdir(); wrong.write_bytes(b'wrong')
            src='../_static/demo.html'
            for href in (src,'../_static/./demo.html','../_downloads/hash/demo.html','../_downloads/hash/%64emo.html'):
                with self.subTest(href=href): verify_interactive_link(page,root,src,[href],active)
            for href in ('','https://example.com/demo.html','../_downloads/wrong/demo.html','../missing/demo.html','../../demo.html','//example.com/demo.html'):
                with self.subTest(href=href), self.assertRaises(AssertionError): verify_interactive_link(page,root,src,[href],active)
            with self.assertRaises(AssertionError): verify_interactive_link(page,root,src,[],active)
            with self.assertRaises(AssertionError): verify_interactive_link(page,root,'../_downloads/wrong/demo.html',[src],active)
            with self.assertRaises(ValueError): verify_interactive_link(page,root,'https://example.com/demo.html',[src],active)

if __name__=='__main__': unittest.main()
