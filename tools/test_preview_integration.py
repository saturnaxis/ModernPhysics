import unittest
import json
import copy
import tempfile
from pathlib import Path
from preview_integration import decorate, check_run, prepare_snapshot, recover, portable_review, require_fast_track
from publish_preview import inventory, identity, canonical, digest

class IntegrationTests(unittest.TestCase):
    def test_decoration(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"home.html"
            p.write_text('<html><head></head><body><a href="/ModernPhysics/a.html">A</a></body></html>')
            decorate(Path(t),"a"*40,"1.3.07.07.03")
            s=p.read_text()
            self.assertIn("noindex",s)
            self.assertIn("/ModernPhysics/preview/a.html",s)
            self.assertIn("Development preview",s)
            self.assertEqual(s.count('id="development-preview-header"'), 1)
            self.assertIn('position:sticky;top:0', s)
            self.assertIn('v1.3.07.07.03', s)
            self.assertIn('/commit/' + 'a'*40 + '">' + 'a'*12 + '</a>', s)
            self.assertIn('href="/ModernPhysics/home.html"', s)

    def test_pending_regression_banner(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t)/"home.html"
            path.write_text("<html><head></head><body>Review</body></html>")
            decorate(Path(t), "a"*40, "1.4.05.01", regression_pending=True)
            self.assertIn("Regression acceptance pending", path.read_text())
            self.assertIn("a"*40, path.read_text())
            self.assertIn("Published edition", path.read_text())

    def test_preview_has_no_analytics(self):
        with tempfile.TemporaryDirectory() as t:
            p=Path(t)/"home.html"
            p.write_text('<html><head><script>keep(1)</script>'
                         '<script async src="https://www.googletagmanager.com/gtag/js?id=G-X"></script>'
                         "<script>\nfunction gtag(){ dataLayer.push(arguments); }\ngtag('config', 'G-X');\n</script>"
                         '<script src="_static/keep.js"></script></head><body>Text</body></html>')
            decorate(Path(t),"a"*40,"1.4.04")
            s=p.read_text()
            for gone in ("googletagmanager","gtag","G-X"):
                self.assertNotIn(gone,s)
            self.assertIn("<script>keep(1)</script>",s)
            self.assertIn('<script src="_static/keep.js"></script>',s)

    def test_interactive_does_not_receive_preview_header(self):
        with tempfile.TemporaryDirectory() as t:
            path = Path(t)/"_static"/"interactive.html"
            path.parent.mkdir()
            path.write_text("<html><head></head><body>Plot</body></html>")
            decorate(Path(t), "a"*40, "1.4.02")
            self.assertNotIn("development-preview-header", path.read_text())
            self.assertIn("noindex", path.read_text())

    def test_portable_review_and_pinned_colab(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            page = root/"Chapter_4"/"atom.html"
            page.parent.mkdir()
            original = ('<html><head></head><body>'
                        '<img src="/ModernPhysics/preview/_static/figure.svg">'
                        '<a href="/ModernPhysics/home.html">Published</a>'
                        '<a href="https://colab.research.google.com/github/saturnaxis/ModernPhysics/blob/main/Chapter_4/atom.ipynb">Colab</a>'
                        '<script>const href="/ModernPhysics/preview/test.html";</script>'
                        '</body></html>')
            page.write_text(original)
            self.assertEqual(portable_review(root,"a"*40),1)
            s = page.read_text()
            self.assertIn('src="../_static/figure.svg"',s)
            self.assertIn('https://saturnaxis.github.io/ModernPhysics/home.html',s)
            self.assertIn('/blob/'+"a"*40+'/Chapter_4/atom.ipynb',s)
            self.assertIn('const href="/ModernPhysics/preview/test.html"',s)

    def test_review_rejects_unexpected_colab_branch(self):
        with tempfile.TemporaryDirectory() as t:
            p = Path(t)/"home.html"
            p.write_text('<html><head></head><body><a href="https://colab.research.google.com/github/saturnaxis/ModernPhysics/blob/unknown/a.ipynb">A</a></body></html>')
            with self.assertRaisesRegex(ValueError,"unexpected ModernPhysics Colab"):
                portable_review(Path(t),"a"*40)

    def test_review_requires_comprehensive_zero_exit_report(self):
        root = Path(__file__).parent
        manifests = json.loads((root/"preflight_suites.json").read_text())
        browsers = json.loads((root/"browser_suites.json").read_text())
        src, tree = "a"*40, "b"*40
        report = {"status":"passed","auto_scope":"comprehensive","clean":True,
            "commit":src,"tree":tree,
            "final_provenance":{"clean":True,"commit":src,"tree":tree},
            "plan":dict(manifests,browser=browsers,build=True),
            "stages":[dict(name=k,status="passed",exit_code=0) for k in
                ("source","scientific","clean","build","thebe","rendered","browser")]}
        require_fast_track(report,src)
        for change in ("browser","stage","tree","scope"):
            bad = copy.deepcopy(report)
            if change == "browser": bad["plan"]["browser"].pop()
            if change == "stage": bad["stages"][-1]["exit_code"] = 1
            if change == "tree": bad["final_provenance"]["tree"] = "c"*40
            if change == "scope": bad["auto_scope"] = "routine"
            with self.subTest(change=change), self.assertRaises(ValueError):
                require_fast_track(bad,src)

    def test_recovery(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            p=root/"p"; d=root/"d"
            for x in (p,d):
                x.mkdir(); (x/"home.html").write_text(x.name)
            a=identity("a"*40,"1.3.00",inventory(p))
            b=identity("b"*40,"1.3.07.07.03",inventory(d))
            tx=root/"tx"
            anchor=prepare_snapshot(tx,p,a,digest(canonical(a)),d,b,digest(canonical(b)))
            self.assertEqual(recover(tx,anchor,None),"reconcile")
            self.assertEqual(recover(tx,anchor,anchor),"committed")
            (tx/"site/home.html").write_text("bad")
            with self.assertRaises(ValueError): recover(tx,anchor,anchor)
    def test_run_metadata(self):
        run=dict(id=1,run_attempt=2,head_sha="a"*40,head_branch="dev",workflow_id=3,conclusion="success",status="completed",event="push",head_repository={"full_name":"saturnaxis/ModernPhysics"})
        art=dict(workflow_run={"id":1},expired=False,name="preview-candidate-1-2",digest="sha256:"+"b"*64)
        self.assertEqual(check_run(run,art,"a"*40,"dev",3),"b"*64)
        art["expired"]=True
        with self.assertRaises(ValueError): check_run(run,art,"a"*40,"dev",3)

if __name__ == "__main__": unittest.main()
