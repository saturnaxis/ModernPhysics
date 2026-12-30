import hashlib
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from recovery_input import materialize
from live_retention_rehearsal import validate_custody

ROOT = Path(__file__).resolve().parents[1]


class RecoveryInputTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.event = self.root / "event.json"
        self.output = self.root / "custody.json"

    def invoke(self, event, env):
        self.event.write_text(json.dumps({"inputs": event}))
        materialize(self.event, env, self.output)

    def test_exact_bytes_and_create_only(self):
        raw = '{"example": "independent custody"}'
        with patch("recovery_input.validate_custody") as check:
            self.invoke({"external_custody": raw}, {"EXTERNAL_CUSTODY": raw})
            check.assert_called_once_with(json.loads(raw))
            self.assertEqual(self.output.read_bytes(), raw.encode())
            with self.assertRaises(FileExistsError):
                self.invoke({"external_custody": raw}, {"EXTERNAL_CUSTODY": raw})
            self.assertEqual(self.output.read_bytes(), raw.encode())

    def test_missing_and_blank(self):
        for event, env, reason in [
            ({}, {}, "empty event custody"),
            ({"external_custody": " "}, {"EXTERNAL_CUSTODY": " "}, "empty event custody"),
            ({"external_custody": "{}"}, {}, "empty environment custody"),
            ({"external_custody": "{}"}, {"EXTERNAL_CUSTODY": ""}, "empty environment custody"),
        ]:
            with self.subTest(reason=reason), self.assertRaisesRegex(ValueError, reason):
                self.invoke(event, env)
            self.assertFalse(self.output.exists())

    def test_mismatch(self):
        with self.assertRaisesRegex(ValueError, "event/environment custody mismatch"):
            self.invoke({"external_custody": "{}"}, {"EXTERNAL_CUSTODY": "[]"})
        self.assertFalse(self.output.exists())

    def test_invalid_json_and_schema(self):
        for raw in ["not json", "{}"]:
            with self.subTest(raw=raw), self.assertRaises(ValueError):
                self.invoke({"external_custody": raw}, {"EXTERNAL_CUSTODY": raw})
            self.assertFalse(self.output.exists())

    def test_workflow_isolation(self):
        workflow = (ROOT / ".github/workflows/trusted-retention-recovery.yml").read_text()
        for forbidden in ["contents: write", "pages: write", "id-token: write", "deploy-pages", "upload-pages-artifact", "environment:"]:
            self.assertNotIn(forbidden, workflow)
        for required in ["required: true", "persist-credentials: false", "contents: read", "python tools/recovery_input.py", "test \"$rc\" = 42", "tag identity mismatch", "bundle digest mismatch", "missing custody record"]:
            self.assertIn(required, workflow)
        self.assertLess(workflow.index("python tools/recovery_input.py"), workflow.index("python tools/live_retention_rehearsal.py restore"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
