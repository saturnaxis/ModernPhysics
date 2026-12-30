import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import authenticated_rehearsal as a
from publish_preview import canonical, digest

class Tests(unittest.TestCase):
    def test_missing_custody(self):
        with patch.object(a, "PreIntentRetention") as client:
            for value in ({}, None, {"snapshot_head":"a"*40}):
                with self.assertRaises(ValueError): a.read_retained("fake", value)
            client.assert_not_called()

    def test_readback_and_tamper(self):
        intent = {"example": 1}
        ih = digest(canonical(intent))
        bundle = dict(schema=1, mode="pre-submission-intent", snapshot_head="a"*40,
                      intent_sha256=ih, intent=intent)
        raw = canonical(bundle)
        custody = dict(snapshot_head="a"*40, tag_sha="b"*40,
                       bundle_sha256=digest(raw), intent_sha256=ih)
        with patch.object(a, "PreIntentRetention") as client:
            client.return_value.read_intent.return_value = raw
            self.assertEqual(a.read_retained("fake", custody), raw)
            client.return_value.read_intent.assert_called_once_with("a"*40,"b"*40,digest(raw))
            with self.assertRaises(ValueError):
                a.read_retained("fake", {**custody,"intent_sha256":"0"*64})

    def test_activation_blocked(self):
        with patch.object(a,"ACTIVATED",True), patch.object(a,"inspect_approved") as inspect:
            with self.assertRaises(ValueError): a.run("unused","fake")
            inspect.assert_not_called()

    def test_rehearsal_reports_limits(self):
        def offline(root, token):
            root.mkdir()
            (root/"receipt.json").write_bytes(canonical({"synthetic_outcome":True}))
        with tempfile.TemporaryDirectory() as tmp, patch.object(a,"inspect_approved",return_value={"files":{}}), patch.object(a,"rehearsal",side_effect=offline):
            result=a.run(Path(tmp)/"run","fake")
            self.assertFalse(result["publication_authorized"])
            self.assertIsNone(result["authoritative_outcome"])
            self.assertEqual(result["remote_retention"],"not-proven")
            self.assertEqual(result["independent_custody"],"not-proven")

if __name__ == "__main__":
    unittest.main()
