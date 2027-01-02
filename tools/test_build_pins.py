"""Hosted builds must use exact package versions and immutable actions."""
from pathlib import Path
import re
import unittest

ROOT = Path(__file__).resolve().parents[1]
WORKFLOWS = sorted((ROOT/".github/workflows").glob("*.yml"))


def lines(name):
    rows = (line.split("#")[0].strip() for line in (ROOT/name).read_text().splitlines())
    return [row for row in rows if row]


def normal(name):
    return re.sub(r"[-_.]+", "-", name).lower()


class Pins(unittest.TestCase):
    def test_actions_are_immutable(self):
        for path in WORKFLOWS:
            uses = re.findall(r"uses:\s*(\S+)", path.read_text())
            self.assertTrue(uses)
            for action in uses:
                self.assertRegex(action, r"^[\w./-]+@[0-9a-f]{40}$", path.name)

    def test_every_direct_requirement_is_locked(self):
        lock = {}
        for row in lines("constraints-build.txt"):
            match = re.fullmatch(r"([\w.-]+)==([\w.+!]+)", row)
            self.assertIsNotNone(match, row)
            self.assertNotIn(normal(match[1]), lock)
            lock[normal(match[1])] = match[2]
        for name in ("requirements-build.txt", "requirements-browser.txt"):
            for row in lines(name):
                package, _, version = row.partition("==")
                package = normal(re.match(r"[\w.-]+", package)[0])
                self.assertIn(package, lock)
                if version:
                    self.assertEqual(lock[package], version, package)

    def test_workflow_installs_use_the_lock(self):
        text = "\n".join(p.read_text() for p in WORKFLOWS)
        installs = re.findall(r"pip install -r requirements-\S+.*", text)
        self.assertEqual(len(installs), 4)
        for command in installs:
            self.assertIn("-c constraints-build.txt -c constraints-security.txt", command)


if __name__ == "__main__":
    unittest.main()
