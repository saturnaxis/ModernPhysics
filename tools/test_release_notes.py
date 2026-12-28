"""Regression checks for release-title formatting and exact-version extraction."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import check_book


class ReleaseNotesTests(unittest.TestCase):
    def notes(self, version, log):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            (root / "Design").mkdir()
            (root / "VERSION").write_text(version + "\n")
            (root / "Design/CHANGELOG.md").write_text(log)
            with patch.object(check_book, "ROOT", root):
                return check_book.release_notes()

    def test_titled_heading(self):
        self.assertEqual(self.notes("1.2.03.01", "## v1.2.03.01 — Narrative Scientific Exposition\n**Release summary:** Example.\n\n- Detail.\n"), "**Release summary:** Example.\n\n- Detail.")

    def test_legacy_heading(self):
        self.assertEqual(self.notes("1.2.03", "## v1.2.03\nOld notes.\n"), "Old notes.")

    def test_exact_version_with_subrelease(self):
        log = "## v1.2.03.01 — Narrative\nNew notes.\n## v1.2.03 — Assignments\nParent notes.\n"
        self.assertEqual(self.notes("1.2.03", log), "Parent notes.")
        self.assertEqual(self.notes("1.2.03.01", log), "New notes.")

    def test_nested_subrelease(self):
        log = "## v1.2.06.04.01 — Zoom\nNew notes.\n## v1.2.06.04 — Layout\nParent notes.\n"
        self.assertEqual(self.notes("1.2.06.04.01", log), "New notes.")
        self.assertEqual(self.notes("1.2.06.04", log), "Parent notes.")

    def test_missing_parent(self):
        with self.assertRaises(ValueError):
            self.notes("1.2.03", "## v1.2.03.01 — Narrative\nNew notes.\n")

    def test_duplicate_version(self):
        with self.assertRaises(ValueError):
            self.notes("1.2.03", "## v1.2.03 — Assignments\nNotes.\n## v1.2.03\nOther.\n")

    def test_empty_notes(self):
        with self.assertRaises(ValueError):
            self.notes("1.2.03", "## v1.2.03 — Assignments\n\n")


class TypographyVersionTests(unittest.TestCase):
    def test_six_component_release(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / 'Design').mkdir()
            (root / 'VERSION').write_text('1.3.06.04.02.01\n')
            (root / 'Design/CHANGELOG.md').write_text('# Change log\n\n## v1.3.06.04.02.01 — Typography\n**Release summary:** Refine labels.\n')
            with patch.object(check_book, 'ROOT', root):
                self.assertIn('Refine labels.', check_book.release_notes())
                (root / 'VERSION').write_text('1.3.06.04.02.01.01\n')
                with self.assertRaisesRegex(ValueError, 'Invalid VERSION'):
                    check_book.release_notes()

if __name__ == "__main__":
    unittest.main()
