import copy
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch, Mock

import authoritative_reconciliation as policy
import deployment_evidence as evidence
from publish_preview import canonical, digest
from test_authoritative_reconciliation import Journal
from preview_transaction import SnapshotJournal


class Tests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = evidence.IntentStore(self.tmp.name)
        self.j = Journal()
        self.head = self.j.head()
        anchor = digest(canonical(self.j.record["production"]))
        for module in (policy, evidence):
            p = patch.object(module, "PRODUCTION_ANCHOR", anchor)
            p.start()
            self.addCleanup(p.stop)
        self.trusted = dict(publisher_sha="b"*40, workflow_id=21,
                            workflow_path=".github/workflows/trusted-publisher.yml", creator_id=42)
        self.intent = dict(repository=policy.REPO, snapshot_head=self.head, anchor=self.j.anchor,
                           production_anchor=anchor, publisher_sha="b"*40, workflow_id=21,
                           workflow_path=self.trusted["workflow_path"], run_id=11, run_attempt=2,
                           artifact_id=12, artifact_sha256="c"*64, artifact_name="combined-pages-11-2",
                           mode="trusted-publication-intent", synthetic=False)
        self.ih = self.store.create_intent(self.j, self.head, self.intent, self.trusted)
        self.receipt = dict(intent_sha256=self.ih, deployment_id=13, pages_deployment_id="d"*40,
                            mode="trusted-deployment-submission", synthetic=False)
        self.rh = self.store.bind_submission(self.j, self.head, self.ih, self.receipt, self.trusted)
        repo = {"id": evidence.REPOSITORY_ID}
        arun = dict(id=11, head_sha="b"*40, head_branch="main",
                    repository_id=repo["id"], head_repository_id=repo["id"])
        self.data = {
            "/actions/runs/11": dict(id=11, run_attempt=2, workflow_id=21, path=self.trusted["workflow_path"],
                                      repository=repo, head_repository=repo, head_branch="main",
                                      head_sha="b"*40, status="completed"),
            "/actions/artifacts/12": dict(id=12, name=self.intent["artifact_name"], expired=False,
                                           digest="sha256:"+"c"*64, workflow_run=arun),
            "/deployments/13": dict(id=13, sha="b"*40, ref="main", environment="github-pages",
                                     creator={"id":42}, payload=dict(intent_sha256=self.ih,
                                                                   pages_deployment_id="d"*40)),
            "/deployments/13/statuses?per_page=100": [
                dict(id=30, state="success", environment="github-pages", creator={"id":42}),
                dict(id=29, state="in_progress", environment="github-pages", creator={"id":42})],
            "/pages/deployments/"+"d"*40: {"status":"succeed"}}
        self.reader = Mock()
        self.reader.get.side_effect = lambda key: copy.deepcopy(self.data[key])

    def inspect(self):
        return evidence.inspect_outcome(self.j, self.head, self.store, self.ih, self.rh,
                                        self.trusted, self.reader)

    def test_success_restart(self):
        self.store = evidence.IntentStore(self.tmp.name)
        result = self.inspect()
        self.assertEqual(result["status"], "success")
        self.assertFalse(result["publication_authorized"])
        self.assertIsNone(result["authoritative_outcome"])
        self.assertEqual(self.j.head(), self.head)
        self.assertEqual(self.reader.get.call_count, 5)

    def test_checkpoint_restart_and_rejections(self):
        record, anchor = evidence.recovery_checkpoint(
            self.j, self.head, self.store, self.ih, self.rh, self.trusted)
        store = evidence.IntentStore(self.tmp.name)
        def recover(value, sha):
            return evidence.recover_from_checkpoint(
                self.j, self.head, store, value, sha, self.trusted, self.reader)
        result = recover(record, anchor)
        self.assertFalse(result["publication_authorized"])
        self.assertIsNone(result["authoritative_outcome"])
        self.reader.reset_mock()
        for change in ({"snapshot_head":"f"*40}, {"mode":"synthetic"},
                       {"intent_sha256":"0"*64}, {"receipt_sha256":"0"*64}):
            altered = {**record, **change}
            with self.assertRaises(ValueError):
                recover(altered, anchor)
            with self.assertRaises(ValueError):
                recover(altered, digest(canonical(altered)))
        self.reader.get.assert_not_called()

    def test_retained_bundle_fresh_store(self):
        raw, anchor = evidence.retention_bundle(
            self.j, self.head, self.store, self.ih, self.rh, self.trusted)
        checkpoint, ch = evidence.recovery_checkpoint(
            self.j, self.head, self.store, self.ih, self.rh, self.trusted)
        self.tmp.cleanup()
        result = evidence.recover_retained(
            self.j, self.head, raw, anchor, ch, self.trusted, self.reader)
        self.assertEqual(result["status"], "success")
        self.assertFalse(result["publication_authorized"])
        self.assertIsNone(result["authoritative_outcome"])

    def test_retained_bundle_rejections(self):
        import json
        raw, anchor = evidence.retention_bundle(
            self.j, self.head, self.store, self.ih, self.rh, self.trusted)
        ch = json.loads(raw)["checkpoint_sha256"]
        for key, value in (("schema", True), ("intent", {**self.intent, "run_id":99}),
                           ("receipt", {**self.receipt, "deployment_id":99}),
                           ("checkpoint_sha256", "0"*64)):
            altered = canonical({**json.loads(raw), key:value})
            for sha in (anchor, digest(altered)):
                with self.assertRaises(ValueError):
                    evidence.recover_retained(self.j, self.head, altered, sha, ch,
                                              self.trusted, self.reader)
        with self.assertRaises(ValueError):
            evidence.recover_retained(self.j, self.head, raw, anchor, "0"*64,
                                      self.trusted, self.reader)
        self.j.current = "f"*40
        with self.assertRaises(ValueError):
            evidence.recover_retained(self.j, self.head, raw, anchor, ch,
                                      self.trusted, self.reader)
        self.reader.get.assert_not_called()

    def test_remote_retention_restart_and_create_only(self):
        remote = {}
        sha = "a"*40
        name = "preview-retention/" + self.head
        def request(method, path, body=None):
            if method == "POST" and path == "/git/tags":
                remote["tag"] = dict(sha=sha, tag=body["tag"], message=body["message"],
                                     object=dict(sha=body["object"], type=body["type"]))
                return remote["tag"]
            if method == "POST" and path == "/git/refs":
                if "ref" in remote:
                    raise ValueError("already exists")
                remote["ref"] = dict(ref=body["ref"], object=dict(sha=body["sha"], type="tag"))
                return remote["ref"]
            if method == "GET" and path == "/git/ref/tags/" + name:
                return remote["ref"]
            if method == "GET" and path == "/git/tags/" + sha:
                return remote["tag"]
            raise AssertionError((method, path))
        transport = evidence.RemoteRetention("token_example")
        transport._request = Mock(side_effect=request)
        anchors = transport.retain(self.j, self.head, self.store, self.ih, self.rh, self.trusted)
        with self.assertRaises(ValueError):
            transport.retain(self.j, self.head, self.store, self.ih, self.rh, self.trusted)
        self.tmp.cleanup()
        restarted = evidence.RemoteRetention("token_example")
        restarted._request = Mock(side_effect=request)
        result = restarted.recover(self.j, self.head, *anchors, self.trusted, self.reader)
        self.assertFalse(result["publication_authorized"])
        self.assertIsNone(result["authoritative_outcome"])
        self.reader.reset_mock()
        for record, key, bad in (("ref", "object", {"sha":"f"*40,"type":"tag"}),
                                 ("tag", "message", "{}"),
                                 ("tag", "object", {"sha":"f"*40,"type":"commit"})):
            original = remote[record][key]
            remote[record][key] = bad
            with self.assertRaises(ValueError):
                restarted.recover(self.j, self.head, *anchors, self.trusted, self.reader)
            remote[record][key] = original
        self.j.current = "f"*40
        with self.assertRaises(ValueError):
            restarted.recover(self.j, self.head, *anchors, self.trusted, self.reader)
        self.reader.get.assert_not_called()
        self.assertTrue(all(c.args[0] == "GET" for c in restarted._request.call_args_list))

    def test_failure_requires_both_sources(self):
        self.data["/deployments/13/statuses?per_page=100"][0]["state"] = "failure"
        with self.assertRaises(ValueError): self.inspect()
        self.data["/pages/deployments/"+"d"*40]["status"] = "deployment_failed"
        self.assertEqual(self.inspect()["status"], "failure")

    def test_create_only_and_missing_receipt(self):
        with self.assertRaises(FileExistsError):
            self.store.create_intent(self.j, self.head, self.intent, self.trusted)
        with self.assertRaises(FileExistsError):
            self.store.bind_submission(self.j, self.head, self.ih, self.receipt, self.trusted)
        (Path(self.tmp.name)/(self.head+".receipt.json")).unlink()
        with self.assertRaises(FileNotFoundError): self.inspect()
        self.reader.get.assert_not_called()

    def test_tampering_and_independent_digest(self):
        self.ih = "0"*64
        with self.assertRaises(ValueError): self.inspect()
        self.ih = digest(canonical(self.intent))
        p = Path(self.tmp.name)/(self.head+".intent.json")
        p.write_bytes(canonical({**self.intent, "run_id":99}))
        with self.assertRaises(ValueError): self.inspect()
        self.reader.get.assert_not_called()

    def test_bootstrap_and_stale(self):
        self.j.current = evidence.BOOTSTRAP
        with self.assertRaises(ValueError):
            self.store.create_intent(self.j, self.j.current,
                                     {**self.intent, "snapshot_head":self.j.current}, self.trusted)
        with self.assertRaises(ValueError): self.inspect()
        self.reader.get.assert_not_called()

    def test_mutations(self):
        cases = [
            ("/actions/runs/11","run_attempt",3), ("/actions/runs/11","head_branch","development"),
            ("/actions/runs/11","workflow_id",22), ("/actions/runs/11","status","in_progress"),
            ("/actions/runs/11","head_repository",{"id":0}),
            ("/actions/artifacts/12","digest","sha256:"+"0"*64),
            ("/actions/artifacts/12","expired",True), ("/actions/artifacts/12","name","other"),
            ("/deployments/13","payload",{}), ("/deployments/13","creator",{"id":1}),
            ("/deployments/13","environment","other"), ("/deployments/13","ref","other"),
            ("/pages/deployments/"+"d"*40,"status","unknown")]
        for path,key,value in cases:
            with self.subTest(path=path,key=key):
                previous = self.data[path][key]
                self.data[path][key] = value
                with self.assertRaises(ValueError): self.inspect()
                self.data[path][key] = previous

    def test_status_history(self):
        path = "/deployments/13/statuses?per_page=100"
        original = self.data[path]
        for statuses in ([], original*50, list(reversed(original)),
                         [dict(original[0], state="pending"), original[1]],
                         [original[0], dict(original[1], state="failure")],
                         [dict(original[0], creator={"id":99})]):
            with self.subTest(statuses=len(statuses)):
                self.data[path] = statuses
                with self.assertRaises(ValueError): self.inspect()

    def test_head_changes_during_retrieval(self):
        def get(key):
            self.j.current = "f"*40
            return self.data[key]
        self.reader.get.side_effect = get
        with self.assertRaises(ValueError): self.inspect()

    def test_proposal_cannot_finalize_rehearsal(self):
        journal = Mock()
        journal.state.return_value = {"status":"pending", "anchor":self.j.anchor}
        proposal = self.inspect()
        with self.assertRaises(ValueError):
            SnapshotJournal.reconcile(journal, self.head, None, self.j.anchor, proposal)
        journal._append.assert_not_called()

    def test_intent_and_receipt_schema_rejections(self):
        for change in ({"synthetic":True}, {"publisher_sha":"0"*40}, {"artifact_id":True},
                       {"artifact_name":"combined-pages-11-1"}, {"production_anchor":"0"*64}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                evidence.validate_intent({**self.intent, **change}, self.trusted, self.j, self.head)
        for change in ({"synthetic":True}, {"pages_deployment_id":"../other"},
                       {"intent_sha256":"0"*64}, {"deployment_id":True}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                evidence.validate_receipt({**self.receipt, **change}, self.ih)


class ReaderTests(unittest.TestCase):
    @patch("deployment_evidence.http.client.HTTPSConnection")
    def test_get_only_and_no_redirect_or_pagination(self, connection):
        reader = evidence.GitHubEvidenceReader("token_example")
        conn = connection.return_value
        response = conn.getresponse.return_value
        response.status = 200
        response.getheader.return_value = None
        response.read.return_value = b'{"status":"succeed"}'
        self.assertEqual(reader.get("/pages/deployments/"+"a"*40), {"status":"succeed"})
        connection.assert_called_once_with("api.github.com", timeout=30)
        self.assertEqual(conn.request.call_args.args[:2],
                         ("GET", "/repos/saturnaxis/ModernPhysics/pages/deployments/"+"a"*40))
        self.assertEqual(conn.request.call_args.kwargs["headers"]["Authorization"], "Bearer token_example")
        for status, link in ((302,None),(403,None),(200,"next")):
            response.status, response.getheader.return_value = status, link
            with self.assertRaises(ValueError): reader.get("/deployments/13")
        response.status, response.getheader.return_value = 200, None
        response.read.return_value = b" "*(evidence.LIMIT+1)
        with self.assertRaises(ValueError): reader.get("/deployments/13")
        for path in ("https://example.com", "/deployments/13/../14", "/actions/runs/11?next=1"):
            with self.assertRaises(ValueError): reader.get(path)

if __name__ == "__main__":
    unittest.main()
