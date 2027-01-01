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
