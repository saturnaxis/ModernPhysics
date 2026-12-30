import unittest
import tempfile
from pathlib import Path
from preview_integration import decorate, check_run, prepare_snapshot, recover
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
