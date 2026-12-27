import json
from pathlib import Path
import tempfile
import unittest

from clean_rendered_thebe import clean, process, BOOTSTRAP
from check_book import Media, script_errors

FIXTURE = (Path(__file__).parent / 'fixtures/thebe-hosted-scripts.html').read_bytes()
KEEP = ('<!doctype html>\r\n<!-- <script>const THEBE_JS_URL = "comment";</script> -->\r\n'
        '<a href="https://colab.research.google.com/github/saturnaxis/ModernPhysics/blob/main/Chapter_3/example.ipynb">Colab</a>'
        '<a href="../_sources/Chapter_3/example.ipynb">Download</a>'
        '<iframe src="../_static/compton-scattering.html"></iframe>'
        '<img src="figure.png"><video src="animation.mp4"></video>'
        '<script>const ordinary = "λ";</script><p>Physics &amp; astronomy</p>').encode()


class Cleanup(unittest.TestCase):
    def test_capture_excerpt_and_preservation(self):
        data = KEEP + FIXTURE
        out, removals = clean(data)
        self.assertEqual(out, KEEP + b'\n' * 4)
        self.assertEqual([r['kind'] for r in removals], ['bootstrap', 'loader', 'bootstrap', 'kernel-config'])
        self.assertEqual(clean(out), (out, []))
        parsed = Media(); parsed.feed(out.decode())
        self.assertFalse(script_errors(parsed.scripts))

    def test_colab_only_hosted_forms(self):
        for name in ('home', 'chapter'):
            with self.subTest(page=name):
                fixture = (Path(__file__).parent / f'fixtures/thebe-colab-only-{name}.html').read_bytes()
                out, removals = clean(KEEP + fixture)
                self.assertEqual(out, KEEP + b'\n' * 4)
                self.assertEqual([r['kind'] for r in removals], ['bootstrap', 'loader', 'bootstrap', 'kernel-config'])
                self.assertEqual(clean(out), (out, []))
                # A changed repo/ref or additional statements are not allowlisted.
                for changed in (fixture.replace(b'"master"', b'"other"'),
                                fixture.replace(b'binder-examples/jupyter-stacks-datascience', b'unknown/repo'),
                                fixture.replace(b'predefinedOutput: true', b'predefinedOutput: true, extra: true')):
                    with self.assertRaises(ValueError):
                        clean(changed)

    def test_unknown_fails_closed(self):
        for markup in (
            '<script>const THEBE_JS_URL = "different";</script>',
            '<script>' + BOOTSTRAP + '; alert("keep");</script>',
            '<script src="../_static/sphinx-thebe.js?v=unknown"></script>',
            '<script type="text/x-thebe-config">{unknown:true}</script>',
            '<script async src="../_static/sphinx-thebe.js" onload="other()"></script>',
            '<script>const THEBE_JS_URL = "unterminated";',
        ):
            with self.subTest(markup=markup), self.assertRaises(ValueError):
                clean(markup.encode())

    def test_tree_preflight_and_asset_exclusion(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp); root = base / 'html'; root.mkdir()
            report = base / 'cleanup.json'
            index = root / 'index.html'; index.write_bytes(KEEP + FIXTURE)
            bad = root / 'bad.html'; bad.write_text('<script>const THEBE_JS_URL = "unknown";</script>')
            static = root / '_static'; static.mkdir()
            asset = static / 'activity.html'; asset.write_bytes(FIXTURE)
            original = index.read_bytes()
            result = process(root, report)
            self.assertEqual(result['status'], 'failed')
            self.assertEqual(index.read_bytes(), original)
            self.assertEqual(json.loads(report.read_text())['pages_changed'], 0)
            bad.unlink()
            result = process(root, report)
            self.assertEqual(result['pages_changed'], 1)
            self.assertEqual(result['scripts_planned_for_removal'], 4)
            self.assertEqual(asset.read_bytes(), FIXTURE)
            self.assertEqual(process(root, report)['pages_changed'], 0)


if __name__ == '__main__':
    unittest.main()
