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
    def test_pr20_scope(self):
        from milestone_security_exception import REPO, BRANCH, verify_pr20
        env = dict(GITHUB_REPOSITORY=REPO, GITHUB_EVENT_NAME="pull_request", GITHUB_REF="refs/pull/20/merge")
        base = dict(ref="main", repo=dict(full_name=REPO), sha="ddbeb4d4cfd94ef96cde8ef64a16009278c571a6")
        head = dict(ref=BRANCH[11:], repo=dict(full_name=REPO), sha="b"*40)
        event = dict(number=20, pull_request=dict(base=base, head=head))
        args = dict(env=env, event=event, version="1.4.00", parents=[base["sha"],head["sha"]],
                    head_parents=["68ed5ca887480ea00a7da25e1ee80b5af2584e86"])
        verify_pr20(**args)
        for change in (dict(version="1.5.00"), dict(event=dict(event, number=21)),
                       dict(env=dict(env, GITHUB_EVENT_NAME="push")), dict(parents=[]),
                       dict(head_parents=[]), dict(env=dict(env,GITHUB_REF="refs/heads/main")),
                       dict(event=dict(event,pull_request=dict(base=base,head=dict(head,repo=dict(full_name="fork")))))):
            with self.assertRaises(ValueError):
                verify_pr20(**{**args, **change})

    def test_clean(self):
        self.assertEqual(classify(report({"name":"example","version":"1","vulns":[]}), 0, ""), [])

if __name__ == "__main__":
    unittest.main()
