import tempfile
import unittest
from pathlib import Path
from check_book import Media, script_errors, launch_errors

class Integrity(unittest.TestCase):
    def parse(self, html):
        p = Media(); p.feed(html); return p

    def test_disabled(self):
        for markup in ('<script>const THEBE_JS_URL = "x";</script>', '<script src="../_static/sphinx-thebe.js?v=1"></script>', '<script>const thebe_selector = ".cell";</script>', '<script type="text/x-thebe-config">{}</script>'):
            self.assertTrue(script_errors(self.parse(markup).scripts))
        self.assertFalse(script_errors(self.parse('<script>let ordinary = 1;</script>').scripts))

    def test_launch(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d); name = 'Chapter_3/example'; page = root / (name + '.html')
            source = root / '_sources' / (name + '.ipynb'); source.parent.mkdir(parents=True); source.write_text('{}')
            colab = '<a href="https://colab.research.google.com/github/saturnaxis/ModernPhysics/blob/main/Chapter_3/example.ipynb">Colab</a>'
            download = '<a href="../_sources/Chapter_3/example.ipynb">Download</a>'
            def check(markup, notebook=True):
                return launch_errors(self.parse(markup), name, notebook, page, root)
            self.assertFalse(check(colab + download))
            self.assertTrue(check(colab))
            self.assertTrue(check(download))
            self.assertTrue(check(colab.replace('/main/', '/wrong/') + download))
            self.assertTrue(check(colab + download + '<a href="https://mybinder.org/v2/gh/x/y">Binder</a>'))
            self.assertFalse(check('', False))
            source.unlink(); self.assertTrue(check(colab + download))

if __name__ == '__main__': unittest.main()
