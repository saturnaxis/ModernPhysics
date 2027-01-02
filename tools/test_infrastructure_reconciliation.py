"""Exact-source, nonpublishing reconciliation acceptance. No build or remote writes."""
import hashlib
import importlib
import inspect
import json
from pathlib import Path
import subprocess
import unittest
import yaml

ROOT = Path(__file__).resolve().parents[1]
BASE = "246959ab52a0387ca0343e1f6fe3cc2c2f0d8f30"
MAIN = "ddbeb4d4cfd94ef96cde8ef64a16009278c571a6"
COPIED = [
    ".github/workflows/content-recovery.yml",
    ".github/workflows/live-preview-rehearsal.yml",
    ".github/workflows/publication-recovery-evidence.yml",
    ".github/workflows/trusted-bootstrap-evidence.yml",
    ".github/workflows/trusted-live-executor.yml",
    ".github/workflows/trusted-retention-recovery.yml",
    "tools/activation_coordinator.py",
    "tools/activation_rehearsal.py",
    "tools/activation_runtime.py",
    "tools/bootstrap_abandonment.py",
    "tools/bootstrap_evidence.py",
    "tools/bootstrap_lifecycle.py",
    "tools/bootstrap_operational.py",
    "tools/bootstrap_resolution.py",
    "tools/collect_publication_recovery.py",
    "tools/content_verified_recovery.py",
    "tools/live_disposition_preparation.py",
    "tools/live_executor.py",
    "tools/live_preview_rehearsal.py",
    "tools/protected_remote_rehearsal.py",
    "tools/publisher_installation.py",
    "tools/recovery_input.py",
    "tools/remote_transport_plan.py",
    "tools/retention_git_transport.sh",
    "tools/test_accepted_transport_inventory.py",
    "tools/test_activation_coordinator.py",
    "tools/test_activation_runtime.py",
    "tools/test_bootstrap_abandonment.py",
    "tools/test_bootstrap_canonical.py",
    "tools/test_bootstrap_evidence.py",
    "tools/test_bootstrap_lifecycle.py",
    "tools/test_bootstrap_operational.py",
    "tools/test_bootstrap_pagination.py",
    "tools/test_bootstrap_resolution.py",
    "tools/test_bootstrap_waiting.py",
    "tools/test_content_recovery.py",
    "tools/test_live_disposition_preparation.py",
    "tools/test_protected_ruleset_evidence.py",
    "tools/test_recovery_input.py",
    "tools/test_remote_transport_plan.py",
    "tools/test_retention_git_transport.py",
    "tools/test_retention_installation.py",
    "Design/archive/trusted-preview-publisher-read-only.yml",
    "Design/archive/trusted-retention-rehearsal.yml",
    "tools/authoritative_reconciliation.py",
    "tools/deployment_evidence.py",
    "tools/live_retention_rehearsal.py",
    "tools/preview_transaction.py",
    "tools/test_trusted_publisher.py",
    "tools/trusted_publisher.py"
]
CHANGED = [
    "VERSION",
    "Design/CHANGELOG.md",
    "Design/CHAPTER04_DEVELOPMENT_MAP.md",
    "Design/CHAPTER05_HANDOFF.md",
    "tools/test_reading_validation.py",
    "tools/test_infrastructure_reconciliation.py",
    ".github/workflows/infrastructure-offline-acceptance.yml",
    "Design/INFRASTRUCTURE_RECONCILIATION_v1.3.11.02.04.02.md",
    "tools/test_live_executor_candidate.py",
    "tools/test_validated_artifact.py",
    ".github/workflows/pages.yml",
    ".github/workflows/comprehensive-pr.yml",
    "tools/test_milestone_audit_contract.py",
    "Design/MILESTONE_WORKFLOW_RECONCILIATION_v1.3.11.02.05.md",
    "tools/milestone_security_exception.py",
    "tools/test_milestone_security_exception.py",
    "Design/MILESTONE_ACCEPTANCE_v1.3.11.03.md"
]
MODULES = [
    "activation_runtime",
    "activation_coordinator",
    "trusted_publisher",
    "preview_transaction",
    "authoritative_reconciliation",
    "deployment_evidence",
    "content_verified_recovery",
    "live_executor",
    "live_disposition_preparation",
    "publisher_installation",
    "bootstrap_evidence",
    "bootstrap_lifecycle",
    "bootstrap_abandonment",
    "bootstrap_resolution",
    "bootstrap_operational",
    "recovery_input",
    "live_retention_rehearsal",
    "remote_transport_plan",
    "collect_publication_recovery",
    "protected_remote_rehearsal",
    "live_preview_rehearsal",
    "activation_rehearsal",
    "trusted_preview",
    "preview_integration",
    "publish_preview",
    "retrieve_preview_candidate",
    "run_focused_validation",
    "production_bootstrap",
    "publication_rehearsal",
    "verify_preview_roundtrip",
    "run_preflight",
    "run_browser_suites"
]
BRANCH = "integration/v1.3.11.02.04.02"

def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT)

def tree(ref):
    result = {}
    for line in git("ls-tree", "-rz", ref).split(b"\0"):
        if line:
            meta, path = line.split(b"\t", 1)
            result[path.decode()] = meta.decode()
    return result

class Reconciliation(unittest.TestCase):
    def test_exact_authority_and_unchanged_candidate(self):
        # Preserve investigation history without importing any retired files.
        archive = "30780858dedc19b7d8f06c35d84754c888273b75"
        parents = ["6398553bb89fa65915dc195f366b7665bc037926", "9610e2abe30c96173fb30dd865e63e5252055cbb",
                   "369da9eba2631f72da99f3fd9a0274f0dd5b4dbc"]
        self.assertEqual(git("show", "-s", "--format=%P", archive).decode().split(), parents)
        self.assertEqual(tree(archive), tree(parents[0]))
        git("merge-base", "--is-ancestor", archive, "HEAD")
        for revision in ("186715e6e9d148750cd5246c6c8f1bf7f1c91fe2", "6ddc3f8572a97a450a1190b03438da20b70d9b8e"):
            git("merge-base", "--is-ancestor", revision, archive)
        milestone = "aaf7c1d0048c75f06ba32092990bc5b450415268"
        candidate, authority, current = (tree(ref) for ref in (BASE, MAIN, milestone))
        self.assertEqual(git("rev-parse", BASE+"^{tree}").decode().strip(), "2838f74fc4c0c95eb1dd5ebed5b7f80ebe16b462")
        self.assertEqual(git("rev-parse", MAIN+"^{tree}").decode().strip(), "292bafb5325df549df6404f1b8e46a750c5ea4eb")
        expected = dict(candidate)
        for path in COPIED:
            expected[path] = authority[path]
        for path in CHANGED:
            expected[path] = current[path]
        self.assertEqual(current, expected)
        parent = tree("7eea31c6c88168532ce93a765b72482a9cd413e6")
        self.assertEqual({p for p in set(current) | set(parent) if parent.get(p) != current.get(p)},
                         {"VERSION","Design/CHANGELOG.md","Design/CHAPTER04_DEVELOPMENT_MAP.md","Design/MILESTONE_ACCEPTANCE_v1.3.11.03.md","Design/CHAPTER05_HANDOFF.md",".github/workflows/infrastructure-offline-acceptance.yml","tools/test_infrastructure_reconciliation.py"})
        self.assertEqual(git("show",milestone+":VERSION"), b"1.4.00\n")
        self.assertEqual(git("show","HEAD:VERSION"), (ROOT/"VERSION").read_bytes())
        import check_book
        self.assertTrue(check_book.release_notes())
        self.assertEqual(git("rev-parse", milestone+"^").decode().strip(), "7eea31c6c88168532ce93a765b72482a9cd413e6")
        self.assertEqual(git("rev-parse", milestone+"~6").decode().strip(), BASE)
        reconciliation = "68ed5ca887480ea00a7da25e1ee80b5af2584e86"
        self.assertEqual(git("show", "-s", "--format=%P", reconciliation).decode().split(), [milestone, MAIN])
        merged = tree(reconciliation)
        preserved = {p: meta for p, meta in authority.items() if p not in current}
        self.assertEqual(len(preserved), 20)
        self.assertTrue(all(p.startswith("Design/") for p in preserved))
        expected.update(preserved)
        for path in ("Design/CHAPTER04_DEVELOPMENT_MAP.md", ".github/workflows/infrastructure-offline-acceptance.yml",
                     "tools/test_infrastructure_reconciliation.py"):
            expected[path] = merged[path]
        self.assertEqual(merged, expected)
        released = "c906dee3d24b062a57b8c0bbb6d1b25d389b49e1"
        promoted = "991ffa28ac58758c43edc7d88d5cee68d536a8a7"
        self.assertEqual(git("show", "-s", "--format=%P", promoted).decode().split(), [reconciliation])
        first = "0517a159b504d1c0577c55d1090f1c4250677208"
        self.assertEqual(git("show", "-s", "--format=%P", first).decode().split(), [released])
        installed = "cc3262ade190bd5b16d6860149bc755db8a41feb"
        self.assertEqual(git("show", "-s", "--format=%P", installed).decode().split(), [first])
        self.assertEqual(tree(released), tree(promoted))
        final = tree(promoted)
        live = tree(installed)
        self.assertEqual(live, tree("314c84e872c6d94f2938b589352c580df3044942"))
        # Historical check: later chapter edits must not fail it.
        tree_head=tree("3cde3dc42f83d6f260fcb461209fae8a154a6175")
        for path, meta in tree_head.items():
            if path.startswith(("Chapter_", "Preamble/", "_static/", "Manim/")):
                self.assertEqual(live.get(path),meta,path)
        for path in live:
            if path.startswith(("Chapter_", "Preamble/", "_static/", "Manim/")):
                self.assertIn(path,tree_head)
        self.assertEqual({p for p in set(live) | set(final) if live.get(p) != final.get(p)},
                         set([".github/workflows/pages.yml",".github/workflows/trusted-preview-publisher.yml",".github/workflows/comprehensive-pr.yml",".github/workflows/infrastructure-offline-acceptance.yml","tools/activation_runtime.py","tools/test_milestone_publication.py","tools/test_infrastructure_reconciliation.py","tools/milestone_security_exception.py","tools/test_milestone_audit_contract.py","Design/MILESTONE_PUBLICATION.md","tools/test_content_recovery.py","tools/test_validated_artifact.py"]))
        self.assertEqual({p for p in set(merged) | set(final) if merged.get(p) != final.get(p)},
                         set([".github/workflows/infrastructure-offline-acceptance.yml","tools/test_infrastructure_reconciliation.py",".github/workflows/comprehensive-pr.yml","tools/test_milestone_audit_contract.py","tools/milestone_security_exception.py","tools/test_milestone_security_exception.py"]))

    def test_protected_asset_and_manifests(self):
        path = ROOT/"Chapter_3/Ulrey1918_Tungsten_Bremsstrahlung.png"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), "9db4be3e641bf43114649c9268cc93a8fa307a5908b9911f1c478601911aa0ed")
        for file, sha in (("preflight_suites.json","180a9ee6c04d1b527acfd3596962bb22ada401f1"),
                          ("browser_suites.json","22709e407bf0252fe005c4050bd8371036d4f5b0")):
            self.assertEqual(git("hash-object","tools/"+file).decode().strip(), sha)
        p = json.loads((ROOT/"tools/preflight_suites.json").read_text())
        b = json.loads((ROOT/"tools/browser_suites.json").read_text())
        self.assertEqual([len(p[k]) for k in ("source","scientific","rendered")]+[len(b)], [12,35,13,20])
        for command in [*p["source"], *p["scientific"], *p["rendered"], *b]:
            for name in command:
                if name.startswith("tools/"):
                    self.assertTrue((ROOT/name).is_file(), name)

    def test_transitive_imports_and_callable_contracts(self):
        for name in MODULES:
            self.assertIsNotNone(importlib.import_module(name))
        import activation_runtime as runtime
        import trusted_publisher as publisher
        import preview_transaction as tx
        import deployment_evidence as evidence
        import authoritative_reconciliation as policy
        import live_retention_rehearsal as retention
        self.assertFalse(runtime.ACTIVE)
        self.assertFalse(publisher.ACTIVATED)
        for f, key in ((tx.SnapshotJournal.prepare,"policy"),
                       (evidence.recover_retained,"observer"),
                       (publisher.combined_metadata,"status")):
            self.assertIn(key, inspect.signature(f).parameters)
            self.assertEqual(inspect.signature(f).parameters[key].kind, inspect.Parameter.KEYWORD_ONLY)
        for fn in (policy.production_anchor, policy.validate_policy, retention.validate_custody,
                   retention.prepare_retention, runtime.official_prepare, runtime.official_retain):
            self.assertTrue(callable(fn))

    def test_publication_candidate_requires_comprehensive_and_clean(self):
        from preview_integration import require_fast_track
        source = "a"*40
        manifests = json.loads((ROOT/"tools/preflight_suites.json").read_text())
        browsers = json.loads((ROOT/"tools/browser_suites.json").read_text())
        report = dict(auto_scope="comprehensive", status="passed", clean=True, commit=source, tree="b"*40,
                      plan=dict(manifests, browser=browsers, build=True),
                      stages=[dict(name=k,status="passed",exit_code=0) for k in
                              ("source","scientific","clean","build","thebe","rendered","browser")],
                      final_provenance=dict(clean=True,commit=source,tree="b"*40))
        require_fast_track(report, source)
        for change in (dict(auto_scope="routine"), dict(plan=dict(report["plan"],browser=browsers[:-1])),
                       dict(final_provenance=dict(report["final_provenance"],clean=False))):
            with self.assertRaises(ValueError):
                require_fast_track(dict(report, **change), source)

    def test_integration_branch_cannot_run_focused_publication_candidate(self):
        from run_focused_validation import guard
        env = dict(GITHUB_ACTIONS="true",GITHUB_EVENT_NAME="push",GITHUB_REF="refs/heads/"+BRANCH)
        with self.assertRaises(ValueError):
            guard(env, True)

    def test_offline_workflow_isolation(self):
        workflow = yaml.safe_load((ROOT/".github/workflows/pages.yml").read_text())
        self.assertEqual(workflow["permissions"], {"contents":"read"})
        self.assertEqual(set(workflow.get("on",workflow.get(True))),{"pull_request","workflow_dispatch","push"})
        self.assertEqual(set(workflow["jobs"]), {"build","preview-build"})
        job = workflow["jobs"]["build"]
        self.assertNotIn("environment", job)
        self.assertTrue(all(v=="read" for v in job["permissions"].values()))
        self.assertNotIn("continue-on-error", job)
        steps = job["steps"]
        self.assertTrue(all(not s.get("uses","").startswith(("actions/deploy-pages@","actions/upload-pages-artifact@","actions/configure-pages@")) for s in steps))
        self.assertTrue(all("jupyter-book build" not in s.get("run","") for s in steps))
        self.assertEqual(steps[0]["with"]["persist-credentials"], False)

if __name__ == "__main__":
    unittest.main()
