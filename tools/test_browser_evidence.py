import tempfile
import unittest
from pathlib import Path
import browser_evidence as e


class Evidence(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)/'repo'
        self.out = Path(self.tmp.name)/'html'
        self.root.mkdir(); self.out.mkdir()
        e.git(self.root, 'init', '-q')
        e.git(self.root, 'config', 'user.email', 'fixture@example.invalid')
        e.git(self.root, 'config', 'user.name', 'Fixture')
        (self.root/'test.py').write_text('pass\n')
        e.git(self.root, 'add', '.')
        e.git(self.root, 'commit', '-qm', 'fixture')
        (self.out/'index.html').write_text('hello')
        self.env = dict.fromkeys(['python','playwright','chromium','os_image','fonts','launch_config'], 'fixture')

    def capture(self): return e.fingerprint(self.root,self.out,self.env)

    def test_match(self):
        a = self.capture(); b = self.capture()
        self.assertTrue(e.compare(a,b)['exact_match'])
        self.assertFalse(e.compare(a,b)['publication_eligible'])
        self.assertEqual(e.compare(a,b)['browser_required'],20)

    def test_rendered(self):
        a = self.capture(); (self.out/'index.html').write_text('changed')
        self.assertFalse(e.compare(a,self.capture())['exact_match'])

    def test_environment(self):
        a = self.capture(); self.env['chromium']='different'
        self.assertFalse(e.compare(a,self.capture())['exact_match'])
        del self.env['fonts']
        with self.assertRaises(ValueError): self.capture()

    def test_dirty(self):
        (self.root/'test.py').write_text('changed')
        with self.assertRaises(ValueError): self.capture()

    def test_untracked(self):
        (self.root/'extra').write_text('changed')
        with self.assertRaises(ValueError): self.capture()

    def test_commit(self):
        a = self.capture(); e.git(self.root,'commit','--allow-empty','-qm','new')
        self.assertFalse(e.compare(a,self.capture())['exact_match'])

    def test_symlink(self):
        (self.out/'link').symlink_to(self.out/'index.html')
        with self.assertRaises(ValueError): self.capture()

if __name__ == '__main__': unittest.main()
