"""Exact-source, complete-gate, same-run artifact regression fixtures."""
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
import zipfile

import validated_artifact as va


class ArtifactTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.top = Path(self.tmp.name)
        self.root = root = self.top/'repo'
        root.mkdir()
        self.html = root/'_build/html'
        self.html.mkdir(parents=True)
        (self.html/'home.html').write_text('<h1>Book</h1>')
        (self.html/'version.json').write_text('{"version":"1.3.07.04.12"}')
        (self.html/'.nojekyll').touch()
        (self.html/'_static').mkdir()
        (self.html/'_static/media.bin').write_bytes(bytes(range(256)))
        (root/'VERSION').write_text('1.3.07.04.12\n')
        (root/'.gitignore').write_text('_build/\npreflight-diagnostics/\nbrowser-diagnostics/\n')
        (root/'tools').mkdir()
        for name in ('preflight_suites.json', 'browser_suites.json'):
            (root/'tools'/name).write_bytes((va.ROOT/'tools'/name).read_bytes())
        self.git('init', '-q')
        self.git('add', '.')
        self.git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid', 'commit', '-qm', 'fixture')
        self.env = {'GITHUB_ACTIONS': 'true', 'GITHUB_JOB': 'build',
                    'GITHUB_REPOSITORY': 'example/ModernPhysics', 'GITHUB_RUN_ID': '123',
                    'GITHUB_RUN_ATTEMPT': '1', 'GITHUB_SHA': va.git(root, 'rev-parse', 'HEAD'),
                    'GITHUB_REF': 'refs/pull/2/merge', 'GITHUB_EVENT_NAME': 'pull_request',
                    'GITHUB_BASE_REF': 'main', 'GITHUB_WORKFLOW_SHA': 'a'*40,
                    'GITHUB_WORKFLOW_REF': 'example/ModernPhysics/.github/workflows/pages.yml@refs/pull/2/merge'}
        manifests = va.read_json(root/'tools/preflight_suites.json')
        manifests['browser'] = va.read_json(root/'tools/browser_suites.json')
        for stage, commands in manifests.items():
            folder = self.folder(stage)
            folder.mkdir(parents=True)
            count = len(commands)
            rows = [{'index': i, 'command' if stage != 'browser' else 'suite': cmd, 'exit_code': 0}
                    for i, cmd in enumerate(commands, 1)]
            metrics = {'success': True, 'expected': count, 'executed': count,
                       'workers': 2 if stage in ('scientific', 'browser') else 1}
            if stage == 'browser':
                for i, row in enumerate(rows, 1):
                    row['timeout_seconds'] = 600 if i == 1 else 180
                metrics['suite_timeout_seconds'] = {str(r['index']): r['timeout_seconds'] for r in rows}
            va.write_json(folder/'summary.json', rows)
            va.write_json(folder/'metrics.json', metrics)
        self.initial = self.top/'initial.json'
        self.snapshot = self.top/'snapshot.json'
        self.bundle = self.top/'bundle'
        self.target = self.top/'verified'

    def git(self, *args):
        subprocess.check_call(['git', *args], cwd=self.root, stdout=subprocess.DEVNULL)

    def folder(self, stage):
        return self.root/('browser-diagnostics' if stage == 'browser' else 'preflight-diagnostics/'+stage)

    def capture(self):
        va.capture(self.root, self.env, self.initial)
        va.write_json(self.snapshot, va.inventory(self.html))

    def seal(self):
        self.capture()
        return va.seal(self.root, self.env, self.initial, self.snapshot, self.bundle)

    def verify(self, sha, env=None):
        return va.verify(self.root, env or self.env, self.initial, self.bundle, self.target, sha)

    def edit(self, path, fn):
        data = va.read_json(path)
        fn(data)
        path.write_text(json.dumps(data))

    def test_round_trip_pr(self):
        sha = self.seal()
        result = self.verify(sha)
        self.assertFalse(result['production_context'])
        self.assertEqual(result['mandatory_invocations'], 80)
        self.assertEqual(va.inventory(self.html), va.inventory(self.target))
        self.assertTrue((self.target/'.nojekyll').exists())

    def test_round_trip_main(self):
        self.env.update(GITHUB_EVENT_NAME='push', GITHUB_REF='refs/heads/main',
                        GITHUB_WORKFLOW_REF='example/ModernPhysics/.github/workflows/pages.yml@refs/heads/main')
        result = self.verify(self.seal())
        self.assertTrue(result['production_context'])

    def test_reject_cross_run_attempt_context(self):
        sha = self.seal()
        for change in ({'GITHUB_RUN_ID': '124'}, {'GITHUB_RUN_ATTEMPT': '2'},
                       {'GITHUB_EVENT_NAME': 'push', 'GITHUB_REF': 'refs/heads/main'},
                       {'GITHUB_WORKFLOW_SHA': 'b'*40}, {'GITHUB_SHA': '0'*40}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                self.verify(sha, dict(self.env, **change))
        self.assertFalse(self.target.exists())

    def test_reject_focused_or_wrong_workflow(self):
        for change in ({'GITHUB_JOB': 'focused-development'}, {'GITHUB_ACTIONS': 'false'},
                       {'GITHUB_WORKFLOW_REF': 'example/ModernPhysics/.github/workflows/focused-development.yml@refs/heads/main'},
                       {'GITHUB_BASE_REF': 'development'}, {'GITHUB_REF': 'refs/heads/main'}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                va.identity(self.root, dict(self.env, **change))

    def test_reject_dirty_checkout(self):
        (self.root/'unexpected').touch()
        with self.assertRaisesRegex(ValueError, 'dirty.*unexpected'):
            va.identity(self.root, self.env)
        (self.root/'unexpected').unlink()
        (self.root/'VERSION').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'dirty.*VERSION'):
            va.identity(self.root, self.env)

    def test_reject_post_render_change(self):
        self.capture()
        (self.html/'home.html').write_text('changed')
        with self.assertRaisesRegex(ValueError, 'HTML changed'):
            va.seal(self.root, self.env, self.initial, self.snapshot, self.bundle)

    def test_reject_incomplete_or_failed_gate(self):
        p = self.folder('scientific')/'summary.json'
        original = p.read_bytes()
        for change in (lambda rows: rows.pop(), lambda rows: rows[0].update(exit_code=1),
                       lambda rows: rows[0].update(command=['python', 'wrong.py']),
                       lambda rows: rows[0].update(index=2)):
            self.edit(p, change)
            with self.assertRaises(ValueError):
                va.evidence(self.root)
            p.write_bytes(original)
        self.edit(self.folder('rendered')/'metrics.json', lambda m: m.update(success=False))
        with self.assertRaises(ValueError):
            va.evidence(self.root)

    def test_reject_timeout_workers(self):
        p = self.folder('browser')/'summary.json'
        self.edit(p, lambda rows: rows[0].update(timeout_seconds=180))
        with self.assertRaisesRegex(ValueError, 'timeout'):
            va.evidence(self.root)
        self.edit(p, lambda rows: rows[0].update(timeout_seconds=600))
        self.edit(self.folder('browser')/'metrics.json', lambda m: m.update(workers=1))
        with self.assertRaisesRegex(ValueError, 'worker'):
            va.evidence(self.root)

    def test_reject_receipt_or_archive_tamper(self):
        sha = self.seal()
        receipt = self.bundle/'receipt.json'
        original = receipt.read_bytes()
        self.edit(receipt, lambda r: r.update(mode='focused'))
        with self.assertRaisesRegex(ValueError, 'receipt digest'):
            self.verify(sha)
        with self.assertRaisesRegex(ValueError, 'not comprehensive'):
            self.verify(va.digest(receipt))
        receipt.write_bytes(original)
        with (self.bundle/'html.zip').open('ab') as out:
            out.write(b'tampered')
        with self.assertRaisesRegex(ValueError, 'archive digest'):
            self.verify(sha)

    def test_reject_injected_archive_path_even_with_updated_digest(self):
        self.seal()
        archive = self.bundle/'html.zip'
        with zipfile.ZipFile(archive, 'a') as z:
            z.writestr('../injected', 'bad')
        receipt = self.bundle/'receipt.json'
        self.edit(receipt, lambda r: r.update(archive_sha256=va.digest(archive)))
        with self.assertRaisesRegex(ValueError, 'archive inventory'):
            self.verify(va.digest(receipt))
        self.assertFalse(self.target.exists())
        self.assertFalse((self.top/'injected').exists())

    def test_reject_changed_archive_content_even_with_updated_digest(self):
        self.seal()
        archive = self.bundle/'html.zip'
        archive.unlink()
        original = (self.html/'home.html').read_bytes()
        (self.html/'home.html').write_bytes(b'x'*len(original))
        with zipfile.ZipFile(archive, 'w') as z:
            for name in va.inventory(self.html):
                z.write(self.html/name, name)
        (self.html/'home.html').write_bytes(original)
        self.edit(self.bundle/'receipt.json', lambda r: r.update(archive_sha256=va.digest(archive)))
        with self.assertRaisesRegex(ValueError, 'extracted file digest'):
            self.verify(va.digest(self.bundle/'receipt.json'))
        self.assertFalse(self.target.exists())

    def test_reject_symlinks(self):
        (self.html/'link').symlink_to(self.root/'VERSION')
        with self.assertRaisesRegex(ValueError, 'non-regular'):
            va.inventory(self.html)

    def test_reject_existing_destination(self):
        sha = self.seal()
        self.target.mkdir()
        (self.target/'old').touch()
        with self.assertRaises(FileExistsError):
            self.verify(sha)
        self.assertTrue((self.target/'old').exists())

    def test_workflow_order_and_scope(self):
        # The former direct validated-artifact deployment was superseded by
        # a read-only milestone producer and separately authenticated publisher.
        import yaml
        milestone = yaml.safe_load((va.ROOT/va.PATH).read_text())
        self.assertEqual(set(milestone.get("on", milestone.get(True))), {"workflow_dispatch","pull_request","push"})
        self.assertEqual(milestone["permissions"], {"contents":"read"})
        self.assertEqual(set(milestone["jobs"]), {"build","preview-build"})
        self.assertEqual(milestone[True]["push"]["branches"], ["development"])
        preview = milestone["jobs"]["preview-build"]
        self.assertEqual(preview["permissions"], {"contents":"read","actions":"read"})
        self.assertNotIn("environment",preview)
        self.assertIn("github.event_name == 'push'",preview["if"])
        build = milestone["jobs"]["build"]
        self.assertEqual(build["permissions"], {"contents":"read","pages":"read"})
        self.assertNotIn("environment", build)
        steps = build["steps"]
        ordered = ["Verify explicit milestone request","Audit dependencies before chapter milestone",
                   "Validate active sources","Validate release notes and interactive physics",
                   "Build book","Remove obsolete Thebe scripts from generated pages",
                   "Verify deployment entry points and local media","Validate interactive controls and rendered tabs",
                   "Package verified milestone candidate","Retain milestone candidate"]
        indices = [next(i for i,s in enumerate(steps) if s.get("name")==name) for name in ordered]
        self.assertEqual(indices, sorted(indices))
        for i in indices:
            self.assertFalse(steps[i].get("continue-on-error",False))
        for i in indices[-2:]:
            self.assertEqual(steps[i]["if"], "github.event_name == 'workflow_dispatch' && github.ref == 'refs/heads/main'")
        self.assertIn("milestone_package(", steps[indices[-2]]["run"])
        self.assertEqual(steps[indices[-1]]["with"]["if-no-files-found"], "error")
        self.assertEqual(steps[indices[-1]]["with"]["name"], "milestone-candidate-${{ github.run_id }}-${{ github.run_attempt }}")
        self.assertFalse(any(s.get("uses","").startswith(("actions/deploy-pages@","actions/upload-pages-artifact@")) for s in steps))
        publisher = yaml.safe_load((va.ROOT/".github/workflows/trusted-preview-publisher.yml").read_text())
        triggers = publisher.get("on",publisher.get(True))
        self.assertEqual(set(triggers), {"workflow_run","workflow_dispatch"})
        self.assertEqual(triggers["workflow_run"]["branches"], ["development", "main"])
        self.assertEqual(triggers["workflow_run"]["workflows"], ["ModernPhysics milestone candidate (read-only)"])
        self.assertEqual(triggers["workflow_run"]["types"], ["completed"])
        job = publisher["jobs"]["publish"]
        self.assertEqual(job["environment"],"github-pages")
        self.assertIn("github.ref == 'refs/heads/main'", job["if"])
        self.assertIn("github.run_attempt == '1'",job["if"])
        self.assertNotIn("MODERNPHYSICS_AUTHORIZATION",job["if"])
        self.assertIn("github.event.workflow_run.event == 'workflow_dispatch'",job["if"])
        self.assertIn("vars.MODERNPHYSICS_AUTOMATIC_PREVIEW == 'enabled'",job["if"])
        names = [s.get("name") for s in job["steps"]]
        ordered = ["Verify exact approval and stage combined site","Upload combined native archive (not a deployment)",
                   "Append pending and retain intent before official action","Deploy official Pages","Verify and retain official publication"]
        indices = [names.index(name) for name in ordered]
        self.assertEqual(indices, sorted(indices))
        self.assertTrue(all(not job["steps"][i].get("continue-on-error",False) for i in indices))
        self.assertEqual(job["steps"][indices[3]]["uses"],"actions/deploy-pages@v4")
        self.assertIn("official-prepare",job["steps"][indices[2]]["run"])
        self.assertIn("official-retain",job["steps"][indices[4]]["run"])
        self.assertFalse(any(s.get("uses","").startswith("actions/deploy-pages@") for s in publisher["jobs"]["reconcile"]["steps"]))


if __name__ == '__main__':
    unittest.main()
