"""Offline checks of release versions and expiring security exceptions."""
from datetime import date
import json
import unittest

from milestone_security_exception import classify
import release_security_audit as a
from release_policy import publishable

TODAY = date(2027, 1, 2)


def row(**changes):
    return {**dict(package="pillow", version="13.0.0", advisory="CVE-1", expires="2027-02-01", reason="why"), **changes}


def report(version="13.0.0", cve="CVE-1"):
    return dict(fixes=[], dependencies=[dict(name="Pillow", version=version,
                                             vulns=[dict(id="GHSA-x", aliases=[cve])])])


class Exceptions(unittest.TestCase):
    def accepted(self, rows, today=TODAY, **finding):
        return classify(report(**finding), 1, "", a.active(rows, today))[0]["accepted"]

    def test_only_the_listed_finding_passes(self):
        self.assertTrue(self.accepted([row()]))
        self.assertFalse(self.accepted([row()], cve="CVE-2"))
        self.assertFalse(self.accepted([row()], version="13.0.1"))
        self.assertFalse(self.accepted([]))

    def test_expiry(self):
        self.assertTrue(self.accepted([row()], today=date(2027, 2, 1)))
        self.assertFalse(self.accepted([row()], today=date(2027, 2, 2)))

    def test_reject_malformed(self):
        for rows in ({}, [row(), row()], [row(reason=" ")], [row(expires="2028-01-01")],
                     [row(expires="soon")], [row(advisory="GHSA-x")], [{"package": "pillow"}]):
            with self.subTest(rows=rows), self.assertRaises(ValueError):
                a.active(rows, TODAY)

    def test_committed_records_are_well_formed(self):
        rows = json.loads(a.EXCEPTIONS.read_text())
        # Relative to their own expiry, so this test does not start failing on a date.
        a.active(rows, min(date.fromisoformat(r["expires"]) for r in rows) if rows else TODAY)


class Versions(unittest.TestCase):
    def test_publishable(self):
        for version in ("1.4.00", "1.4.05", "1.5.00", "1.12.99"):
            self.assertTrue(publishable(version), version)
        for version in ("1.4", "1.4.5", "1.4.05.01", "1.13.00", "1.2.00", "2.0.00", "v1.4.05", "1.4.05\n", None):
            self.assertFalse(publishable(version), version)


if __name__ == "__main__":
    unittest.main()
