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

    def workflow_contract(self, workflow, manifest):
        jobs = workflow['jobs']
        deploy = jobs['deploy']
        self.assertEqual(deploy['needs'], 'build')
        self.assertEqual(deploy['if'], "github.event_name != 'pull_request' && github.ref == 'refs/heads/main'")
        self.assertFalse(jobs['build'].get('continue-on-error', False))
        steps = jobs['build']['steps']
        for stage, command in [('scientific', 'test_reading_metadata.py'),
                               ('scientific', 'test_reading_validation.py'),
                               ('rendered', 'check_reading_validation.py')]:
            self.assertEqual(manifest[stage].count(['python', 'tools/' + command]), 1)
            matches = [i for i, step in enumerate(steps) if step.get('run') == 'python tools/run_preflight.py ' + stage]
            self.assertEqual(len(matches), 1)
            i = matches[0]
            self.assertNotIn('if', steps[i])
            self.assertFalse(steps[i].get('continue-on-error', False))
            uploads = [j for j, step in enumerate(steps) if step.get('uses', '').startswith('actions/upload-pages-artifact@')]
            self.assertEqual(len(uploads), 1)
            self.assertLess(i, uploads[0])
            self.assertEqual(steps[uploads[0]]['if'], deploy['if'])

    def load_contract(self):
        root = Path(__file__).resolve().parents[1]
        return (yaml.safe_load((root / '.github/workflows/pages.yml').read_text()),
                json.loads((root / 'tools/preflight_suites.json').read_text()))

    def test_main_publication_gate(self):
        self.workflow_contract(*self.load_contract())

    def test_gate_rejects_missing_or_optional_validation(self):
        workflow, manifest = self.load_contract()
        manifest['rendered'].remove(['python', 'tools/check_reading_validation.py'])
        with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest)
        workflow, manifest = self.load_contract()
        step = next(s for s in workflow['jobs']['build']['steps'] if s.get('run') == 'python tools/run_preflight.py rendered')
        step['continue-on-error'] = True
        with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest)
        workflow, manifest = self.load_contract()
        workflow['jobs']['deploy']['if'] = 'always()'
        with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest)

    def test_workflow_artifact(self):
        workflow, _ = self.load_contract()
        steps = workflow['jobs']['build']['steps']
        artifacts = [s for s in steps if s.get('uses', '').startswith('actions/upload-artifact@') and s.get('with', {}).get('name') == 'book-validation']
        self.assertEqual(len(artifacts), 1)
        self.assertEqual(artifacts[0]['if'], 'always()')
        paths = artifacts[0]['with']['path'].splitlines()
        for path in ('_build/reading-parsed-audit.json', 'preflight-diagnostics/', 'browser-diagnostics/'):
            self.assertIn(path, paths)

if __name__ == '__main__': unittest.main()
