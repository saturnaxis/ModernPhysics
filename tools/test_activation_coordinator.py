import unittest
from unittest.mock import Mock,patch
from activation_coordinator import disposition,publish_pending,reconcile
from live_executor import APPROVAL
from publish_preview import canonical
class CoordinatorTests(unittest.TestCase):
    def test_disposition_order(self):
        a,c,e=Mock(),Mock(),Mock()
        result={"outcome":"prepared-transaction-verified"}
        e.return_value=result
        c.read.side_effect=[canonical(APPROVAL),canonical(result)]
        self.assertEqual(disposition(APPROVAL,a,c,e),result)
        a.verify.assert_called_once_with(APPROVAL)
        e.assert_called_once_with(APPROVAL)
        self.assertEqual(c.create.call_count,2)
    def test_bad_authority(self):
        a,c,e=Mock(),Mock(),Mock()
        a.verify.side_effect=ValueError("denied")
        with self.assertRaises(ValueError): disposition(APPROVAL,a,c,e)
        e.assert_not_called()
    def test_bad_readback(self):
        a,c,e=Mock(),Mock(),Mock()
        c.read.return_value=b"wrong"
        with self.assertRaises(ValueError): disposition(APPROVAL,a,c,e)
        e.assert_not_called()
    def test_pending_conflict(self):
        j,t=Mock(),Mock()
        j.head.return_value="pending"
        t.head.return_value="other"
        submit=Mock()
        with self.assertRaises(ValueError): publish_pending(j,"old","pending",Mock(),{}, {},None,None,{},t,Mock(),submit)
        submit.assert_not_called()
    @patch("activation_coordinator.inspect_outcome",side_effect=ValueError("ambiguous"))
    def test_ambiguous_outcome(self,inspect):
        j,t=Mock(),Mock()
        t.head.return_value="pending"
        with self.assertRaises(ValueError): reconcile(j,"pending",None,Mock(),"i","r",{},Mock(),t)
        j.reconcile.assert_not_called()
        t.append.assert_not_called()
if __name__=="__main__": unittest.main()
