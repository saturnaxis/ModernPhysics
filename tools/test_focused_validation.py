import json
import sys
import os
import subprocess
import tempfile
from unittest.mock import patch
import run_focused_validation as focused
import unittest
from pathlib import Path
from run_focused_validation import plan, select, ROOT
from run_preflight import AUDITED


class FocusedTests(unittest.TestCase):
    def setUp(self):
        self.m = json.loads((ROOT/'tools/preflight_suites.json').read_text())
        self.b = json.loads((ROOT/'tools/browser_suites.json').read_text())

    def test_invalid(self):
        for raw in ('0','36','1,1','x','1,'):
            with self.assertRaises(ValueError):
                select(raw,self.m['scientific'])
        with self.assertRaises(ValueError):
            plan('','','',self.m,self.b)

    def test_scientific(self):
        p = plan('2','','',self.m,self.b)
        self.assertEqual(p['source'],self.m['source'])
        self.assertEqual(p['scientific'],[self.m['scientific'][1]])
        self.assertFalse(p['build'])

    def test_audited_group(self):
        p = plan('21','','',self.m,self.b)
        self.assertEqual(tuple(map(tuple,p['scientific'])),AUDITED)

    def test_rendered(self):
        p = plan('','2','',self.m,self.b)
        self.assertTrue(p['build'])
        self.assertEqual(p['scientific'],self.m['scientific'])
        self.assertEqual(p['rendered'],[self.m['rendered'][1]])

    def test_browser(self):
        p = plan('','','1',self.m,self.b)
        self.assertTrue(p['build'])
        self.assertEqual(p['scientific'],self.m['scientific'])
        self.assertEqual(p['rendered'],self.m['rendered'])
        self.assertEqual(p['browser'],[self.b[0]])

    def test_chapter_selection(self):
        for paths in (['VERSION'], ['Design/CHANGELOG.md', 'tools/chapter_evidence.py']):
            selection, scope = focused.chapter_selection(paths, self.m, self.b)
            self.assertEqual(scope, 'routine')
            self.assertEqual(selection['browser'], [])
            self.assertFalse(plan(*(selection[k] for k in focused.KEYS), self.m, self.b)['build'])
        for path, expected in focused.PRESENTATION.items():
            selection, scope = focused.chapter_selection([path, 'VERSION'], self.m, self.b)
            self.assertEqual(scope, 'presentation')
            self.assertEqual(selection['browser'], list(expected))
        for paths in ([], ['_static/custom.css'], ['Chapter_3/experimental-quantum-physics.ipynb'],
                      ['Chapter_4/structure-of-the-atom.ipynb'], ['tools/run_focused_validation.py'],
                      ['UNCLASSIFIED:VERSION'], ['_static/moseley-interactive.html', 'unknown'],
                      list(focused.PRESENTATION)):
            selection, scope = focused.chapter_selection(paths, self.m, self.b)
            self.assertEqual(scope, 'comprehensive')
            self.assertEqual(selection['browser'], list(range(1, 21)))
        with self.assertRaises(ValueError):
            focused.chapter_selection([], self.m, self.b[::-1])

    def test_focused_figure_dependencies(self):
        for path, suites in focused.FIGURE_DEPENDENCIES.items():
            selection, scope = focused.chapter_selection([path, 'VERSION'], self.m, self.b, focused_local=True)
            self.assertEqual(scope, 'presentation')
            self.assertEqual(selection['browser'], sorted({2, 3, 20} | set(suites)))
            p = plan(*(selection[k] for k in focused.KEYS), self.m, self.b)
            self.assertEqual(p['scientific'], self.m['scientific'])
            self.assertEqual(p['rendered'], self.m['rendered'])
            self.assertEqual(p['source'], self.m['source'])
            self.assertEqual(focused.chapter_selection([path], self.m, self.b)[1], 'comprehensive')
            for extra in ('unknown', '_static/custom.css', 'UNCLASSIFIED:'+path):
                self.assertEqual(focused.chapter_selection([path, extra], self.m, self.b, focused_local=True)[1], 'comprehensive')
        with self.assertRaises(ValueError):
            changed = self.b.copy()
            changed[6] = ['wrong.py']
            focused.chapter_selection(['Chapter_4/F05-differential-scattering.svg'], self.m, changed, focused_local=True)

    def test_prose_selection(self):
        selection, scope = focused.chapter_selection(['PROSE:Chapter_4/structure-of-the-atom.ipynb'], self.m, self.b)
        self.assertEqual(scope, 'routine')
        self.assertEqual(selection['browser'], [])
        self.assertTrue(plan(*(selection[k] for k in focused.KEYS), self.m, self.b)['build'])

    def test_production_selection(self):
        with patch.dict(os.environ, {'MP_PRODUCTION_BASE':'a'*40}), patch.object(focused, 'changed_paths', return_value=['VERSION']):
            self.assertEqual(focused.browser.applicable_suites(), [self.b[i-1] for i in (2,3,20)])
        with patch.dict(os.environ, {'MP_PRODUCTION_BASE':'a'*40}), patch.object(focused, 'changed_paths', return_value=['unknown']):
            self.assertEqual(focused.browser.applicable_suites(), self.b)

    def test_comprehensive_dispatch(self):
        selection, scope = focused.chapter_selection(['UNCLASSIFIED:requested'], self.m, self.b)
        self.assertEqual(scope, 'comprehensive')
        self.assertEqual(len(selection['browser']), 20)

    def test_auto_diff(self):
        base = 'a' * 40
        with patch.object(focused.subprocess, 'check_call') as ancestor, \
             patch.object(focused.subprocess, 'check_output', return_value=b'M\x00_static/moseley-interactive.html\x00D\x00old\x00'):
            self.assertEqual(focused.changed_paths(base), ['_static/moseley-interactive.html', 'UNCLASSIFIED:old'])
            ancestor.assert_called_once()
        with self.assertRaises(ValueError):
            focused.changed_paths('HEAD')

    def test_inventory(self):
        self.assertEqual([len(self.m[k]) for k in ('source','scientific','rendered')]+[len(self.b)],[12,35,13,20])


class ExecutionTests(unittest.TestCase):
    setUp = FocusedTests.setUp
    def test_standalone_dependencies(self):
        for i, deps in ((5, [18]), (6, [18, 19]), (12, [7, 8]),
                        (13, [7, 8, 9]), (15, [13, 14]),
                        (17, [2, 17, 20, 21, 22, 23]),
                        (18, [2, 17, 20, 21, 22, 23]),
                        (19, [2, 17, 20, 21, 22, 23])):
            p = plan('', '', str(i), self.m, self.b)
            self.assertFalse(p['build'])
            self.assertEqual(p['rendered'], [])
            self.assertEqual(p['scientific'], [self.m['scientific'][j-1] for j in deps])
        self.assertTrue(plan('', '', '1,5', self.m, self.b)['build'])
        self.assertTrue(plan('', '2', '5', self.m, self.b)['build'])
        self.m['scientific'][17] = ['python', 'wrong.py']
        with self.assertRaises(ValueError):
            plan('', '', '5', self.m, self.b)

    def test_selection_file(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d)/'selection.json'
            path.write_text('{"scientific":[2],"rendered":[],"browser":[]}')
            data, digest = focused.selection_file(path)
            self.assertEqual(data['scientific'], [2])
            self.assertEqual(len(digest), 64)
            for raw in ('{}', '{"scientific":[],"scientific":[],"rendered":[],"browser":[]}',
                        '{"scientific":"2","rendered":[],"browser":[]}',
                        '{"scientific":[],"rendered":[],"browser":[],"extra":[]}'):
                path.write_text(raw)
                with self.assertRaises(ValueError):
                    focused.selection_file(path)
        for raw in ([True], [2.0], ['2'], [0], [2, 2], [36]):
            with self.assertRaises(ValueError):
                select(raw, self.m['scientific'])

    def test_guard(self):
        for event, ref, f, allowed in (
            ('push', 'development/focused/smoke', True, True),
            ('push', 'development/focused/smoke', False, False),
            ('push', 'development/github-integration-pilot', True, False),
            ('push', 'main', True, False),
            ('workflow_dispatch', 'development/github-integration-pilot', False, True),
            ('workflow_dispatch', 'development/github-integration-pilot', True, False),
            ('workflow_dispatch', 'development', False, True),
            ('workflow_dispatch', 'development', True, False),
            ('workflow_dispatch', 'main', False, False),
            ('pull_request', 'development/focused/smoke', True, False)):
            env = {'GITHUB_ACTIONS': 'true', 'GITHUB_EVENT_NAME': event,
                   'GITHUB_REF': 'refs/heads/' + ref}
            if allowed:
                focused.guard(env, f)
            else:
                with self.assertRaises(ValueError):
                    focused.guard(env, f)

    def test_provenance(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            def git(*args):
                subprocess.check_call(['git', *args], cwd=root, stdout=subprocess.DEVNULL)
            git('init', '-q')
            (root/'tracked').write_text('a')
            git('add', 'tracked')
            git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'test')
            self.assertTrue(focused.provenance(root)['clean'])
            (root/'tracked').write_text('b')
            (root/'untracked').touch()
            p = focused.provenance(root)
            self.assertFalse(p['clean'])
            self.assertIn('untracked', p['working_tree_status'])
            self.assertIn('tracked', p['working_tree_status'])

    def invoke(self, args, source=0, science=0, browser_code=0, run_code=0, env=None):
        with tempfile.TemporaryDirectory() as d:
            output = Path(d)
            with patch.object(focused, 'new_output', return_value=output), \
                 patch.object(focused, 'provenance', return_value={'clean': True, 'commit': 'exact'}), \
                 patch.dict(os.environ, env or {}, clear=True), \
                 patch.object(focused.preflight, 'run', side_effect=[source, science, 0]) as pre, \
                 patch.object(focused.browser, 'run', return_value=browser_code) as br, \
                 patch.object(focused.subprocess, 'run') as command, \
                 patch('builtins.print'):
                command.return_value.returncode = run_code
                code = focused.main(args)
                return code, json.loads((output/'plan.json').read_text()), pre.call_args_list, br.call_args_list, command.call_args_list

    def test_fast_track_push_is_comprehensive(self):
        env = {'GITHUB_ACTIONS':'true','GITHUB_EVENT_NAME':'push',
               'GITHUB_REF':'refs/heads/development',
               'GITHUB_SHA':'exact','MP_PUSH_BASE':'a'*40}
        with patch.object(focused, 'changed_paths', return_value=['VERSION']) as changed:
            code, report, pre, br, command = self.invoke(['--selection-file'], env=env)
            changed.assert_not_called()
        self.assertEqual(code, 0)
        self.assertEqual(report['auto_scope'], 'comprehensive')
        self.assertEqual([len(report['plan'][k]) for k in ('source','scientific','rendered','browser')],
                         [12,35,13,20])
        self.assertFalse(report['promotion_eligible'])

    def test_fast_track_scope_does_not_change_other_development(self):
        env = {'GITHUB_ACTIONS':'true','GITHUB_EVENT_NAME':'push',
               'GITHUB_REF':'refs/heads/development/focused/other-validation',
               'GITHUB_SHA':'exact','MP_PUSH_BASE':'a'*40}
        with patch.object(focused, 'changed_paths', return_value=['VERSION']) as changed:
            code, report, pre, br, command = self.invoke(['--selection-file'], env=env)
            changed.assert_called_once_with('a'*40)
        self.assertEqual(code, 0)
        self.assertEqual(report['auto_scope'], 'routine')
        self.assertFalse(report['plan']['build'])

    def test_execution_success(self):
        code, report, pre, br, command = self.invoke(['--browser', '5'])
        self.assertEqual(code, 0)
        self.assertTrue(report['success'])
        self.assertFalse(report['promotion_eligible'])
        self.assertEqual([s['name'] for s in report['stages']], ['source', 'scientific', 'browser'])
        self.assertFalse(command)
        self.assertEqual(pre[1].kwargs['workers'], 4)
        self.assertEqual(br[0].kwargs['workers'], 4)
        self.assertEqual(br[0].kwargs['timeout_overrides'], focused.browser.SUITE_TIMEOUTS)
        self.assertEqual(focused.browser.SUITE_TIMEOUTS[focused.browser.CHAPTER3_SUITE], 600)
        self.assertEqual(focused.browser.BROWSER_TIMEOUT, 180)

    def test_worker_override(self):
        for workers in (1, 2, 4):
            code, report, pre, br, _ = self.invoke(['--browser', '5', '--workers', str(workers)])
            self.assertEqual(code, 0)
            self.assertEqual(report['workers'], workers)
            self.assertEqual(pre[1].kwargs['workers'], workers)
            self.assertEqual(br[0].kwargs['workers'], workers)

    def test_execution_failures(self):
        for kwargs, expected in (({'source': 1}, ['source']),
                                 ({'science': 1}, ['source', 'scientific']),
                                 ({'browser_code': 1}, ['source', 'scientific', 'browser'])):
            code, report, pre, br, command = self.invoke(['--browser', '5'], **kwargs)
            self.assertEqual(code, 1)
            self.assertFalse(report['success'])
            self.assertFalse(report['promotion_eligible'])
            self.assertEqual([s['name'] for s in report['stages']], expected)
            self.assertEqual(report['stages'][-1]['status'], 'failed')
        code, report, pre, br, command = self.invoke(['--browser', '1'], run_code=1)
        self.assertEqual(code, 1)
        self.assertEqual(report['stages'][-1]['name'], 'clean')
        self.assertFalse(br)

    def test_integrated_execution(self):
        code, report, pre, br, command = self.invoke(['--browser', '1'])
        self.assertEqual(code, 0)
        self.assertEqual([s['name'] for s in report['stages']],
                         ['source', 'scientific', 'clean', 'build', 'thebe', 'rendered', 'browser'])
        self.assertEqual(pre[1].kwargs['parallel_group'], AUDITED)
        self.assertEqual(len(pre[2].args[0]), 13)
        self.assertEqual(command[0].args[0], ['jupyter-book', 'clean', '.', '--all'])
        self.assertEqual(command[1].args[0], [sys.executable, 'tools/build_book_isolated.py'])

    def test_plan_invalid_and_wrong_sha(self):
        code, report, pre, br, command = self.invoke(['--scientific', '2', '--plan-only'])
        self.assertEqual(code, 0)
        self.assertEqual(report['status'], 'planned')
        self.assertFalse(report['success'])
        self.assertFalse(pre)
        for args, env in ((['--scientific', '999'], {}),
                          (['--selection-file', '--scientific', '2'], {}),
                          (['--scientific', '2'], {'GITHUB_ACTIONS':'true',
                           'GITHUB_EVENT_NAME':'workflow_dispatch', 'GITHUB_REF':'refs/heads/development/test',
                           'GITHUB_SHA':'wrong'})):
            code, report, pre, br, command = self.invoke(args, env=env)
            self.assertEqual(code, 1)
            self.assertEqual(report['status'], 'failed')
            self.assertFalse(pre)

    def test_hosted_dirty_checkout_rejected(self):
        with tempfile.TemporaryDirectory() as d, patch.object(focused, 'new_output', return_value=Path(d)), \
                patch.object(focused, 'provenance', return_value={'clean': False, 'commit': 'exact'}), \
                patch.dict(os.environ, {'GITHUB_ACTIONS': 'true', 'GITHUB_EVENT_NAME': 'push',
                 'GITHUB_REF': 'refs/heads/development/focused/smoke', 'GITHUB_SHA': 'exact'}, clear=True), \
                patch.object(focused, 'execute') as execute, patch('builtins.print'):
            self.assertEqual(focused.main(['--selection-file']), 1)
            execute.assert_not_called()
            self.assertIn('clean exact workflow SHA', json.loads((Path(d)/'plan.json').read_text())['error'])

    def test_workflow_nonpromotion_contract(self):
        workflow = (ROOT/'Design/archive/focused-development.yml').read_text()
        self.assertIn("branches: ['development/focused/**']", workflow)
        self.assertIn("if: github.event_name == 'pull_request'", workflow)
        self.assertIn('persist-credentials: false', workflow)
        self.assertIn('contents: read', workflow)
        for prohibited in ('contents: write', 'pages: write', 'id-token: write',
                           'deploy-pages', 'upload-pages-artifact', 'pull_request_target:',
                           '\n  build:', 'continue-on-error:'):
            self.assertNotIn(prohibited, workflow)

    def test_fast_track_workflow_contract(self):
        build = (ROOT/'.github/workflows/pages.yml').read_text()
        self.assertIn("push:\n    branches: [development]", build)
        workflow = build.split("\n  preview-build:", 1)[1]
        self.assertIn("github.event_name == 'push'", workflow)
        self.assertIn("tools/hosted_preview.py run", workflow)
        self.assertIn("branches: [development]", build)
        self.assertIn("github.ref == 'refs/heads/development'", workflow)
        self.assertIn("github.repository == 'saturnaxis/ModernPhysics'", workflow)
        for required in ('contents: read','actions: read','persist-credentials: false',
                         'if-no-files-found: error','tools/retrieve_preview_candidate.py'):
            self.assertIn(required,workflow)
        for prohibited in ('contents: write','pages: write','id-token: write',
                           'deploy-pages','upload-pages-artifact','workflow_dispatch:',
                           'pull_request:', 'workflow_run:', 'continue-on-error:',
                           'tools/publication_rehearsal.py','tools/authenticated_rehearsal.py'):
            self.assertNotIn(prohibited,workflow)

    def test_invocation_isolation(self):
        a, b = focused.new_output(), focused.new_output()
        try:
            self.assertNotEqual(a, b)
            self.assertFalse(a.is_relative_to(ROOT))
            (a/'old.json').touch()
            self.assertFalse((b/'old.json').exists())
        finally:
            (a/'old.json').unlink()
            a.rmdir()
            b.rmdir()


if __name__ == '__main__':
    unittest.main()
