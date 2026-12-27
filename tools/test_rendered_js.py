import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_ext'))
from rendered_js_integrity import unique_thebe_scripts, on_page_context
from check_book import Media, script_errors

BODY = 'const THEBE_JS_URL = "https://example.org/thebe.js"; const thebe_selector = ".cell";'
LOADER = '<script src="../_static/sphinx-thebe.js?v=123"></script>'

def inline(body):
    return SimpleNamespace(filename=None, attributes={'body': body})

def errors(html):
    p = Media(); p.feed(html); return script_errors(p.scripts)

class Integrity(unittest.TestCase):
    def test_identical(self):
        a, b = inline(BODY), inline(BODY)
        other = inline('let unrelated = 1;')
        self.assertEqual(unique_thebe_scripts([a, other, b]), [a, other])
    def test_conflict(self):
        a, b = inline(BODY), inline(BODY.replace('.cell', '.other'))
        self.assertEqual(unique_thebe_scripts([a,b]), [a,b])
    def test_context_isolated(self):
        a = inline(BODY); original = [a,a]; context = {'script_files': original}
        on_page_context(None,None,None,context,None)
        self.assertEqual(context['script_files'], [a]); self.assertEqual(len(original),2)
    def test_rendered(self):
        block = '<script>'+BODY+'</script>'
        self.assertFalse(errors(block+LOADER))
        self.assertTrue(errors(block+LOADER+block))
        self.assertTrue(errors(block+LOADER+LOADER))
        self.assertTrue(errors(LOADER))
        self.assertTrue(errors(block))
        self.assertFalse(errors('<script type="application/json">'+BODY+'</script>'))
        self.assertFalse(errors('<p>no Thebe</p>'))

if __name__ == '__main__': unittest.main()
