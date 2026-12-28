import contextlib
import io
import json
from pathlib import Path
import tempfile
import unittest
import yaml
from check_reading_validation import validate, KEYS, EXAMPLE_BASELINE, parsed_entry, render_metadata


class ValidationTests(unittest.TestCase):
    def test_scope_and_fail_closed(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            chapters = [f'Chapter_{i}/chapter.ipynb' for i in range(1, 13)]
            paths = chapters + ['Preamble/intro', 'home']
            (root / '_toc.yml').write_text(yaml.safe_dump({'root': 'home', 'parts': [{'chapters': [{'file': p.removesuffix('.ipynb')} for p in paths[:-1]]}]}))
            for p in paths:
                page = root / '_build/html' / Path(p).with_suffix('.html')
                page.parent.mkdir(parents=True, exist_ok=True)
                page.write_text('<p>100 words | 5 min read</p>' if p in chapters else '<p>Intro</p>')
            report = {'publication_enabled': True, 'chapters': {p: {'comparison': {k: {'source': 1, 'parsed': 2, 'delta': 1} for k in KEYS}, 'parsed_evidence': [{'category': k, 'reason': 'prose', 'words': 2} for k in KEYS - {'example_count'}]} for p in chapters}}
            for p, count in zip(chapters, EXAMPLE_BASELINE):
                report['chapters'][p]['comparison']['example_count'] = {'source': count, 'parsed': count, 'delta': 0}
            for p in chapters:
                e = report['chapters'][p]
                entry = parsed_entry(p, {k: v['parsed'] for k,v in e['comparison'].items()}, {})
                e['estimate'] = entry['estimate']
                (root / '_build/html' / Path(p).with_suffix('.html')).write_text(render_metadata(entry))
            target = root / '_build/reading-parsed-audit.json' 
            def save(): target.write_text(json.dumps(report))
            save()
            with contextlib.redirect_stdout(io.StringIO()): validate(root)
            report['chapters'][chapters[4]]['comparison']['example_count']['parsed'] -= 1
            report['chapters'][chapters[4]]['comparison']['example_count']['delta'] = -1
            save()
            with self.assertRaisesRegex(ValueError, 'Worked-example baseline mismatch'): validate(root)
            report['chapters'][chapters[4]]['comparison']['example_count'] = {'source': EXAMPLE_BASELINE[4], 'parsed': EXAMPLE_BASELINE[4], 'delta': 0}
            report['chapters']['Preamble/intro'] = {}; save()
            with self.assertRaises(ValueError): validate(root)
            del report['chapters']['Preamble/intro']
            report['publication_enabled'] = False; save()
            with self.assertRaises(ValueError): validate(root)
            report['publication_enabled'] = True; save()
            page = root / '_build/html' / Path(chapters[0]).with_suffix('.html')
            original = page.read_text()
            for bad in (original*2, original+'<p>100 words | 5 min read</p>', original.replace('~5 min', '~99 min')):
                page.write_text(bad)
                with self.assertRaises(ValueError): validate(root)
            page.write_text(original)
            (root / '_build/html/Preamble/intro.html').write_text('<section class="etamu-reading-metadata"></section>')
            with self.assertRaises(ValueError): validate(root)

    def test_main_publication_gate(self):
        workflow = yaml.safe_load((Path(__file__).resolve().parents[1] / '.github/workflows/pages.yml').read_text())
        self.assertIn("github.ref == 'refs/heads/main'", workflow['jobs']['deploy']['if'])
        self.assertEqual(workflow['jobs']['deploy']['needs'], 'build')
        steps = workflow['jobs']['build']['steps']
        self.assertTrue(any('python tools/check_reading_validation.py' in step.get('run', '') for step in steps))

    def test_workflow_artifact(self):
        workflow = yaml.safe_load((Path(__file__).resolve().parents[1] / '.github/workflows/pages.yml').read_text())
        steps = workflow['jobs']['build']['steps']
        self.assertTrue(any('_build/reading-parsed-audit.json' in step.get('with', {}).get('path', '') for step in steps))
        self.assertTrue(any('python tools/test_reading_metadata.py' in step.get('run', '') for step in steps))

if __name__ == '__main__': unittest.main()
