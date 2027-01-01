import tempfile
import unittest
from pathlib import Path
from preview_transaction import SnapshotJournal, ZERO
from preview_integration import prepare_snapshot
from publish_preview import identity, inventory, canonical, digest
from snapshot_transport import persist, recover_pending
import subprocess

class TransportTests(unittest.TestCase):
    def test_transport_and_recovery(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            for name in ("source","receiver"):
                subprocess.run(["git","init","--bare",str(root/name)],check=True,capture_output=True)
            journal=SnapshotJournal(root/"source")
            for name in ("prod","preview"):
                (root/name).mkdir()
                (root/name/"home.html").write_text(name)
            p=identity("a"*40,"1.3.07.04.09",inventory(root/"prod"))
            d=identity("b"*40,"1.3.07.07.07.01",inventory(root/"preview"))
            tx=root/"tx"
            anchor=prepare_snapshot(tx,root/"prod",p,digest(canonical(p)),root/"preview",d,digest(canonical(d)))
            pending=journal.prepare(ZERO,tx,anchor)
            with self.assertRaises(ValueError):
                persist(journal,root/"receiver",ZERO,pending)
            self.assertEqual(persist(journal,root/"receiver",ZERO,pending,authorized=True),pending)
            self.assertEqual(recover_pending(root/"receiver",pending)["anchor"],anchor)
            with self.assertRaises(ValueError):
                persist(journal,root/"receiver",ZERO,pending,authorized=True)
            with self.assertRaises(ValueError):
                recover_pending(root/"receiver",ZERO)
            final=journal.reconcile(pending,tx,anchor,dict(anchor=anchor,status="success",deployment_id="1"))
            with self.assertRaises(ValueError):
                persist(journal,root/"receiver",pending,final,authorized=True)
            self.assertEqual(SnapshotJournal(root/"receiver").head(),pending)
if __name__=="__main__":
    unittest.main()
