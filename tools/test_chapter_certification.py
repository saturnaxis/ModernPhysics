import unittest
import chapter_certification as cert

class ChapterCertificationTests(unittest.TestCase):
    def test_certification(self):
        snap = cert.snapshot(*([{"dependency": "a"*64}]*5))
        receipt = dict(chapter="Chapter_3", snapshot=snap, success=True,
                       promotion_eligible=True, complete_browser_coverage=True)
        raw = cert.canonical(receipt)
        sha = cert.digest(raw)
        record = dict(schema=1, chapter="Chapter_3", snapshot=snap, receipt_sha256=sha)
        self.assertTrue(cert.verify(record, "Chapter_3", snap, sha, raw))
        for rec, chapter, fingerprint, anchor, data in (
            ({}, "Chapter_3", snap, sha, raw),
            (record, "Chapter_4", snap, sha, raw),
            (record, "Chapter_3", "b"*64, sha, raw),
            (record, "Chapter_3", snap, None, raw),
            (record, "Chapter_3", snap, sha, raw+b" "),
        ):
            self.assertFalse(cert.verify(rec, chapter, fingerprint, anchor, data))
        receipt["promotion_eligible"] = False
        raw = cert.canonical(receipt)
        sha = cert.digest(raw)
        record["receipt_sha256"] = sha
        self.assertFalse(cert.verify(record, "Chapter_3", snap, sha, raw))

    def test_dependencies(self):
        self.assertEqual(cert.dependency_closure({"chapter":["shared"], "shared":["runtime"], "runtime":[]}, "chapter"), ["chapter","runtime","shared"])
        with self.assertRaises(ValueError):
            cert.dependency_closure({"chapter":["unknown"]}, "chapter")
        with self.assertRaises(ValueError):
            cert.snapshot({}, {}, {}, {}, {})
