import unittest
from live_disposition_preparation import atomic_command,execute,main
from bootstrap_resolution import REF,TAG,BOOTSTRAP,LIVE_URL
class PreparationTests(unittest.TestCase):
    def test_exact(self):
        c=atomic_command("a"*40,"b"*40)
        self.assertIn("--atomic",c)
        self.assertIn("--force-with-lease="+REF+":"+BOOTSTRAP,c)
        self.assertIn("--force-with-lease="+TAG+":",c)
        self.assertEqual(c[-3:],[LIVE_URL,"a"*40+":"+REF,"b"*40+":"+TAG])
    def test_invalid(self):
        with self.assertRaises(ValueError): atomic_command("bad","b"*40)
    def test_disabled(self):
        with self.assertRaises(ValueError): execute()
        with self.assertRaisesRegex(ValueError,"retired"): main()
if __name__=="__main__": unittest.main()
