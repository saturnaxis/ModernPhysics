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

    def workflow_contract(self, workflow, manifest, milestone=False):
        # Publication no longer follows a direct build -> deploy job. Require
        # both comprehensive read-only pathways to retain the same reading gates.
        triggers = workflow.get('on', workflow.get(True))
        self.assertEqual(set(triggers), {'workflow_dispatch'} if milestone else {'pull_request'})
        if not milestone:
            self.assertEqual(triggers['pull_request']['branches'], ['main'])
        jobs = workflow['jobs']
        self.assertEqual(set(jobs), {'build'})
        build = jobs['build']
        self.assertFalse(build.get('continue-on-error', False))
        self.assertEqual(workflow['permissions']['contents'], 'read')
        for permissions in (workflow['permissions'], build.get('permissions', {})):
            self.assertTrue(all(value == 'read' for value in permissions.values()))
        self.assertNotIn('environment', build)
        steps = build['steps']
        self.assertTrue(all(not step.get('uses', '').startswith((
            'actions/deploy-pages@', 'actions/configure-pages@', 'actions/upload-pages-artifact@')) for step in steps))
        for stage, command in [('scientific', 'test_reading_metadata.py'),
                               ('scientific', 'test_reading_validation.py'),
                               ('rendered', 'check_reading_validation.py')]:
            self.assertEqual(manifest[stage].count(['python', 'tools/' + command]), 1)
        commands = ['python tools/run_preflight.py source', 'python tools/run_preflight.py scientific',
                    'python tools/run_preflight.py rendered', 'python tools/run_browser_suites.py']
        indices = []
        for command in commands:
            matches = [i for i, step in enumerate(steps) if step.get('run') == command]
            self.assertEqual(len(matches), 1)
            i = matches[0]; indices.append(i)
            self.assertNotIn('if', steps[i])
            self.assertFalse(steps[i].get('continue-on-error', False))
        self.assertEqual(indices, sorted(indices))
        package = [i for i, step in enumerate(steps) if step.get('name') == 'Package verified milestone candidate']
        uploads = [i for i, step in enumerate(steps) if step.get('name') == 'Retain milestone candidate']
        if milestone:
            self.assertEqual(len(package), 1)
            self.assertEqual(len(uploads), 1)
            self.assertLess(max(indices), package[0])
            self.assertLess(package[0], uploads[0])
            for i in (package[0], uploads[0]):
                self.assertEqual(steps[i]['if'], "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'")
                self.assertFalse(steps[i].get('continue-on-error', False))
            self.assertIn('milestone_package(', steps[package[0]]['run'])
            self.assertTrue(steps[uploads[0]]['uses'].startswith('actions/upload-artifact@'))
            self.assertEqual(steps[uploads[0]]['with']['if-no-files-found'], 'error')
        else:
            self.assertEqual(package + uploads, [])

    def load_contract(self, milestone=False):
        root = Path(__file__).resolve().parents[1]
        name = 'pages.yml' if milestone else 'comprehensive-pr.yml'
        return (yaml.safe_load((root / '.github/workflows' / name).read_text()),
                json.loads((root / 'tools/preflight_suites.json').read_text()))

    def test_main_publication_gate(self):
        for milestone in (False, True):
            self.workflow_contract(*self.load_contract(milestone), milestone=milestone)

    def test_gate_rejects_missing_or_optional_validation(self):
        for milestone in (False, True):
            workflow, manifest = self.load_contract(milestone)
            manifest['rendered'].remove(['python', 'tools/check_reading_validation.py'])
            with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest, milestone)
            workflow, manifest = self.load_contract(milestone)
            step = next(s for s in workflow['jobs']['build']['steps'] if s.get('run') == 'python tools/run_preflight.py rendered')
            step['continue-on-error'] = True
            with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest, milestone)
            workflow, manifest = self.load_contract(milestone)
            workflow['jobs']['deploy'] = {'if': 'always()'}
            with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest, milestone)
        workflow, manifest = self.load_contract(True)
        step = next(s for s in workflow['jobs']['build']['steps'] if s.get('name') == 'Retain milestone candidate')
        step['if'] = 'always()'
        with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest, True)

    def test_workflow_artifact(self):
        for milestone in (False, True):
            workflow, _ = self.load_contract(milestone)
            steps = workflow['jobs']['build']['steps']
            artifacts = [s for s in steps if s.get('uses', '').startswith('actions/upload-artifact@') and s.get('with', {}).get('name') == 'book-validation']
            self.assertEqual(len(artifacts), 1)
            self.assertEqual(artifacts[0]['if'], 'always()')
            paths = artifacts[0]['with']['path'].splitlines()
            for path in ('_build/reading-parsed-audit.json', 'preflight-diagnostics/', 'browser-diagnostics/'):
                self.assertIn(path, paths)

    def test_rejects_deploy_job_and_unguarded_upload(self):
        workflow, manifest = self.load_contract(True)
        workflow['jobs']['deploy'] = {'steps': []}
        with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest, True)
        workflow, manifest = self.load_contract(True)
        next(s for s in workflow['jobs']['build']['steps'] if s.get('name') == 'Retain milestone candidate')['if'] = 'always()'
        with self.assertRaises(AssertionError): self.workflow_contract(workflow, manifest, True)

    def test_isolated_milestone_build_contract(self):
        root = Path(__file__).resolve().parents[1]
        path = root / '.github/workflows/milestone-acceptance.yml'
        if not path.exists():
            self.skipTest('isolated acceptance workflow not present')
        workflow = yaml.safe_load(path.read_text())
        self.assertEqual(workflow['permissions'], {'contents': 'read'})
        steps = workflow['jobs']['acceptance']['steps']
        build = next(s for s in steps if s.get('name') == 'Cold clean build')
        self.assertIn('python tools/build_book_isolated.py', build['run'])
        self.assertNotIn('jupyter-book build', build['run'])
        self.assertFalse(build.get('continue-on-error', False))
        retain = next(s for s in steps if s.get('name') == 'Retain nonpublishing diagnostics')
        self.assertIn('_build/protected-asset-isolation.json', retain['with']['path'])
        self.assertEqual(retain['if'], 'always()')

if __name__ == '__main__': unittest.main()
