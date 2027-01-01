import unittest
from live_executor import ENABLED,execute,APPROVAL,CHILD,TAG_OBJECT
from publisher_installation import ACTIVATED,deployment_gate,BRANCH
class CandidateTests(unittest.TestCase):
    def test_disabled(self):
        self.assertFalse(ENABLED)
        with self.assertRaises(ValueError): execute(None,None,APPROVAL)
    def test_exact(self):
        self.assertEqual(APPROVAL["child"],CHILD)
        self.assertEqual(APPROVAL["tag"],TAG_OBJECT)
    def test_publisher_disabled(self):
        self.assertFalse(ACTIVATED)
        with self.assertRaises(ValueError): deployment_gate()
    def test_branch(self):
        self.assertEqual(BRANCH,"development")
        self.assertNotEqual(BRANCH,"development/focused/chapter04-validation")
if __name__=="__main__": unittest.main()
