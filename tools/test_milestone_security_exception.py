import unittest
from milestone_security_exception import classify

def dep(name="docutils", version="0.21.2", cve="CVE-2026-144963"):
    return {"name": name, "version": version, "vulns": [{"id": "GHSA-example", "aliases": [cve]}]}
def report(*deps):
    return {"dependencies": list(deps), "fixes": []}

class ExceptionTests(unittest.TestCase):
    def test_three_authorized(self):
        rows = classify(report(dep(), dep("Pillow", "13.0.0", "CVE-2026-137940")), 1, "")
        self.assertTrue(all(r["accepted"] for r in rows))
        self.assertTrue(classify(report(dep(cve="CVE-2026-144966")), 1, "")[0]["accepted"])
    def test_unexpected_and_wrong_version(self):
        for item in (dep(cve="CVE-2026-999999"), dep(version="0.22"), dep(name="other")):
            self.assertFalse(classify(report(item), 1, "")[0]["accepted"])
    def test_mixed_alias(self):
        item = dep()
        item["vulns"][0]["aliases"].append("CVE-2026-999999")
        self.assertFalse(classify(report(item), 1, "")[0]["accepted"])
    def test_execution_error_or_malformed(self):
        for data, code, log in ((report(dep()), 2, ""), (report(dep()), 1, "ERROR: network"),
                                (report(dep()), 0, ""), (report(), 0, ""),
                                (report({"name":"x","skip_reason":"unknown"}), 0, "")):
            with self.assertRaises(ValueError):
                classify(data, code, log)
    def test_clean(self):
        self.assertEqual(classify(report({"name":"example","version":"1","vulns":[]}), 0, ""), [])

if __name__ == "__main__":
    unittest.main()
