"""Disposable Git fixtures for the development producer and trusted verifier."""
import copy
import unittest
from unittest.mock import patch
import hosted_preview as h
import test_prepush_validation as fixtures

p = h.p


class Hosted(unittest.TestCase):
    def setUp(self):
        self.fx = fixtures.Prepush()
        self.addCleanup(self.fx.doCleanups)
        self.fx.setUp()
        self.root = self.fx.root
        self.base = self.fx.base

    def head(self):
        return p.git(self.root,"rev-parse","HEAD").decode().strip()

    def example(self):
        self.fx.notebook(4)
        self.fx.commit()
        source = self.head()
        plan = h.scope(self.root,self.base,source)
        final = dict(commit=source,tree=plan["target_tree"],clean=True)
        report = dict(final, mode="development-preview",auto_scope="chapter-local",
                      success=True,status="passed",promotion_eligible=False,comparison_base=self.base,
                      final_provenance=final,build_mode="incremental",plan=plan["commands"],
                      stages=[dict(name=n,status="passed",exit_code=0) for n in h.STAGES])
        return report

    def test_chapter_four(self):
        report = self.example()
        h.verify(self.root,report,self.base,self.head())
        browser = report["plan"]["browser"]
        self.assertEqual(len(browser),18)
        self.assertEqual(browser[-1][-2:],["--chapter","4"])
        self.assertNotIn(list(p.focused.browser.CHAPTER3_SUITE),browser)

    def test_missing_or_untrusted_evidence(self):
        report = self.example()
        for field,value in (("success",False),("promotion_eligible",True),("comparison_base",self.head()),
                            ("tree","a"*40),("stages",report["stages"][:-1]),("clean",False)):
            with self.assertRaises(ValueError):
                h.verify(self.root,dict(report,**{field:value}),self.base,self.head())
        for key in ("browser","scientific","source","rendered"):
            bad = copy.deepcopy(report)
            bad["plan"][key].pop()
            with self.assertRaises(ValueError):
                h.verify(self.root,bad,self.base,self.head())
        report["stages"][1]["exit_code"] = False
        with self.assertRaises(ValueError):
            h.verify(self.root,report,self.base,self.head())

    def test_unpublished_shared_change_requires_full_inventory(self):
        self.fx.change("_static/custom.css")
        self.fx.commit()
        latest = self.head()
        self.fx.notebook(4)
        self.fx.commit()
        self.assertIsNotNone(h.scope(self.root,latest,self.head()))
        self.assertIsNone(h.scope(self.root,self.base,self.head()))
        self.assertIsNone(h.scope(self.root,None,self.head()))
        self.assertIsNone(h.scope(self.root,self.head(),self.base))

    def lightweight_example(self):
        self.fx.change("VERSION", "1.4.05\n")
        self.fx.commit()
        self.base = self.head()
        self.fx.notebook(5)
        self.fx.change("VERSION", "1.4.05.01\n")
        self.fx.commit()
        source = self.head()
        plan = h.light_plan(self.root, self.base, source, self.base)
        final = dict(commit=source, tree=plan["target_tree"], clean=True)
        return dict(final, mode="development-preview-lightweight", auto_scope="chapter-local",
                    comparison_base=self.base, acceptance_base=self.base, regression_status="pending",
                    success=True, status="passed", promotion_eligible=False, final_provenance=final,
                    build_mode="incremental", plan=h.light_commands(plan),
                    stages=[dict(name=n, status="passed", exit_code=0) for n in h.LIGHT_STAGES])

    def test_lightweight_exact_deferred_coverage(self):
        report = self.lightweight_example()
        h.verify(self.root, report, self.base, self.head(), accepted=self.base)
        self.assertEqual(report["plan"]["browser"], [])
        self.assertEqual(report["plan"]["scientific"], [])
        self.assertEqual(len(report["plan"]["source"]), 12)
        self.assertEqual(len(report["plan"]["rendered"]), 13)
        for key, value in (("regression_status", "passed"), ("promotion_eligible", True),
                           ("acceptance_base", self.head()), ("stages", report["stages"][:-1]),
                           ("mode", "development-preview")):
            with self.assertRaises(ValueError):
                h.verify(self.root, dict(report, **{key:value}), self.base, self.head(), accepted=self.base)
        with self.assertRaises(ValueError):
            h.verify(self.root, report, self.base, self.head(), accepted=None)

    def test_lightweight_fallback(self):
        self.lightweight_example()
        last = self.head()
        self.fx.change("_static/custom.css")
        self.fx.commit()
        shared = self.head()
        self.fx.notebook(5, old="New text.", new="Next text.")
        self.fx.change("VERSION", "1.4.05.02\n")
        self.fx.commit()
        self.assertIsNotNone(h.light_plan(self.root, shared, self.head(), shared))
        self.assertIsNone(h.light_plan(self.root, shared, self.head(), self.base))
        self.assertIsNone(h.light_plan(self.root, last, self.head(), self.base))

    def test_lightweight_major_release_requires_regressions(self):
        self.lightweight_example()
        self.fx.change("VERSION", "1.4.05\n")
        self.fx.commit()
        self.assertIsNone(h.light_plan(self.root, self.base, self.head(), self.base))

    def test_cache_content_and_base(self):
        cache = self.root/"_build"
        for path in ("html/index.html",".doctrees/environment.pickle"):
            (cache/path).parent.mkdir(parents=True)
            (cache/path).write_text("fixture")
        with patch.object(h,"ROOT",self.root), patch.object(h,"CACHE",cache), \
                patch.object(h,"SEAL",cache/"preview-cache.json"), patch.object(p,"runtime_key",return_value="fixture"):
            h.seal(self.base)
            self.example()
            plan = h.scope(self.root,self.base,self.head())
            self.assertTrue(h.restore(plan))
            self.assertFalse(h.restore(dict(plan,base=self.head())))
            (cache/"html/index.html").write_text("stale")
            self.assertFalse(h.restore(plan))


if __name__ == "__main__":
    unittest.main()
