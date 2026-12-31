"""Inactive helpers for durable intent and authenticated deployment evidence.

The caller must be a future trusted coordinator, with an independently retained
intent/receipt digest and trusted publisher configuration. No CLI, deployment
submission, remote journal write, credential discovery or workflow activation.
"""
import http.client
import json
import os
from pathlib import Path
import re
import tempfile

from authoritative_reconciliation import REPO, PRODUCTION_ANCHOR, assess, pending_anchor, production_anchor
from publish_preview import canonical, digest

REPOSITORY_ID = 487560633
BOOTSTRAP = "2be75fcf6f0c4a3a91407bb802152fc42fe76b7e"
LIMIT = 2 * 1024 * 1024
INTENT_KEYS = {"repository", "snapshot_head", "anchor", "production_anchor",
               "publisher_sha", "workflow_id", "workflow_path", "run_id",
               "run_attempt", "artifact_id", "artifact_sha256", "artifact_name",
               "mode", "synthetic"}
RECEIPT_KEYS = {"intent_sha256", "deployment_id", "pages_deployment_id",
                "mode", "synthetic"}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def valid_credential(token):
    """Validate safe opaque bearer syntax, not a particular GitHub token format."""
    return isinstance(token, str) and re.fullmatch(r"[A-Za-z0-9._~+/-]+=*", token) is not None


def hexid(value, length):
    return isinstance(value, str) and re.fullmatch(f"[0-9a-f]{{{length}}}", value) is not None


def positive(value):
    return type(value) is int and value > 0


def validate_intent(intent, trusted, journal, expected):
    require(type(intent) is dict and set(intent) == INTENT_KEYS, "invalid intent schema")
    require(intent["mode"] == "trusted-publication-intent" and intent["synthetic"] is False,
            "synthetic intent")
    require(hexid(expected, 40) and expected != BOOTSTRAP, "bootstrap cannot acquire retroactive intent")
    require(intent["repository"] == REPO and intent["snapshot_head"] == expected
            and intent["production_anchor"] == production_anchor(journal, expected)
            and intent["anchor"] == pending_anchor(journal, expected), "snapshot/production mismatch")
    for key in ("publisher_sha", "workflow_id", "workflow_path"):
        require(intent[key] == trusted[key], "untrusted publisher: " + key)
    require(hexid(intent["publisher_sha"], 40) and re.fullmatch(
        r"\.github/workflows/[a-zA-Z0-9_-]+\.ya?ml", intent["workflow_path"]), "invalid publisher")
    for key in ("workflow_id", "run_id", "run_attempt", "artifact_id"):
        require(positive(intent[key]), "invalid identity: " + key)
    require(hexid(intent["artifact_sha256"], 64), "invalid artifact digest")
    require(intent["artifact_name"] == f'combined-pages-{intent["run_id"]}-{intent["run_attempt"]}',
            "artifact not bound to attempt")


def validate_receipt(receipt, intent_hash):
    require(type(receipt) is dict and set(receipt) == RECEIPT_KEYS, "invalid receipt schema")
    require(receipt["mode"] == "trusted-deployment-submission" and receipt["synthetic"] is False
            and receipt["intent_sha256"] == intent_hash, "invalid submission binding")
    require(positive(receipt["deployment_id"]), "invalid deployment identity")
    # Native Pages and generic GitHub deployment IDs are distinct.
    native = receipt["pages_deployment_id"]
    require(isinstance(native, str) and re.fullmatch(r"(?:[0-9a-f]{40}|[1-9][0-9]{0,19})", native),
            "invalid native Pages identity")


class IntentStore:
    """Create-only canonical records on a trusted persistent POSIX filesystem.

    Directory ownership, durability across runners and independent digest
    retention must be provided by the future coordinator, not a candidate.
    A crash before receipt creation leaves unresolved intent; never resubmit.
    """
    def __init__(self, directory):
        self.root = Path(directory)
        require(self.root.is_dir() and not self.root.is_symlink(), "trusted store required")

    def _path(self, head, kind):
        require(hexid(head, 40) and kind in ("intent", "receipt"), "invalid record identity")
        return self.root / (head + "." + kind + ".json")

    def _create(self, head, kind, value):
        path = self._path(head, kind)
        raw = canonical(value)
        fd, name = tempfile.mkstemp(dir=self.root)
        try:
            with os.fdopen(fd, "wb") as out:
                out.write(raw)
                out.flush()
                os.fsync(out.fileno())
            os.link(name, path)  # atomic, cannot overwrite an existing intent
            dfd = os.open(self.root, os.O_DIRECTORY)
            try:
                os.fsync(dfd)
            finally:
                os.close(dfd)
        finally:
            os.unlink(name)
        return digest(raw)

    def _load(self, head, kind, expected_hash):
        require(hexid(expected_hash, 64), "independent record digest required")
        fd = os.open(self._path(head, kind), os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        with os.fdopen(fd, "rb") as handle:
            import stat
            require(stat.S_ISREG(os.fstat(handle.fileno()).st_mode), "not a regular record")
            raw = handle.read(LIMIT + 1)
        require(len(raw) <= LIMIT and digest(raw) == expected_hash, "durable record digest mismatch")
        value = json.loads(raw)
        require(canonical(value) == raw, "noncanonical durable record")
        return value

    def create_intent(self, journal, expected, intent, trusted):
        validate_intent(intent, trusted, journal, expected)
        return self._create(expected, "intent", intent)

    def bind_submission(self, journal, expected, intent_hash, receipt, trusted):
        intent = self._load(expected, "intent", intent_hash)
        validate_intent(intent, trusted, journal, expected)
        validate_receipt(receipt, intent_hash)
        return self._create(expected, "receipt", receipt)

    def read(self, journal, expected, intent_hash, receipt_hash, trusted):
        intent = self._load(expected, "intent", intent_hash)
        validate_intent(intent, trusted, journal, expected)
        receipt = self._load(expected, "receipt", receipt_hash)
        validate_receipt(receipt, intent_hash)
        return intent, receipt


class GitHubEvidenceReader:
    """Authenticated GET only; fixed host, no redirects, no pagination ambiguity."""
    def __init__(self, token):
        require(valid_credential(token), "credential required")
        self._token = token

    def get(self, path):
        require(re.fullmatch(r"/(?:actions/(?:runs|artifacts)/[1-9][0-9]*|"
                             r"deployments/[1-9][0-9]*(?:/statuses\?per_page=100)?|"
                             r"pages/deployments/(?:[0-9a-f]{40}|[1-9][0-9]{0,19}))", path),
                "unexpected evidence endpoint")
        conn = http.client.HTTPSConnection("api.github.com", timeout=30)
        try:
            conn.request("GET", "/repos/" + REPO + path, headers={
                "Authorization": "Bearer " + self._token,
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "ModernPhysics-inactive-evidence"})
            response = conn.getresponse()
            require(response.status == 200 and not response.getheader("Link"),
                    "unavailable, redirected or paginated evidence")
            raw = response.read(LIMIT + 1)
            require(len(raw) <= LIMIT, "oversized evidence")
            return json.loads(raw)
        finally:
            conn.close()


def inspect_outcome(journal, expected, store, intent_hash, receipt_hash, trusted, reader):
    """Read live metadata against independently anchored durable records.

    Future publisher must supply an exact generic deployment payload and native
    Pages submission receipt. Missing native/generic binding is not recoverable
    by guessing IDs, using old deployments or treating absence as failure.
    """
    intent, receipt = store.read(journal, expected, intent_hash, receipt_hash, trusted)
    run = reader.get(f'/actions/runs/{intent["run_id"]}')
    art = reader.get(f'/actions/artifacts/{intent["artifact_id"]}')
    require(run.get("repository", {}).get("id") == REPOSITORY_ID
            and run.get("head_repository", {}).get("id") == REPOSITORY_ID
            and run.get("head_branch") == "main"
            and run.get("head_sha") == intent["publisher_sha"]
            and run.get("id") == intent["run_id"]
            and run.get("run_attempt") == intent["run_attempt"]
            and run.get("workflow_id") == intent["workflow_id"]
            and run.get("path") == intent["workflow_path"]
            and run.get("status") == "completed", "publisher run mismatch or unresolved")
    arun = art.get("workflow_run", {})
    require(art.get("id") == intent["artifact_id"] and art.get("name") == intent["artifact_name"]
            and art.get("digest") == "sha256:" + intent["artifact_sha256"]
            and art.get("expired") is False
            and arun.get("id") == intent["run_id"] and arun.get("head_sha") == intent["publisher_sha"]
            and arun.get("head_branch") == "main" and arun.get("repository_id") == REPOSITORY_ID
            and arun.get("head_repository_id") == REPOSITORY_ID, "artifact identity mismatch")
    dep_id = receipt["deployment_id"]
    dep = reader.get(f"/deployments/{dep_id}")
    payload = {"intent_sha256": intent_hash, "pages_deployment_id": receipt["pages_deployment_id"]}
    require(positive(trusted["creator_id"]) and dep.get("id") == dep_id
            and dep.get("sha") == intent["publisher_sha"] and dep.get("ref") == "main"
            and dep.get("environment") == "github-pages"
            and dep.get("creator", {}).get("id") == trusted["creator_id"]
            and dep.get("payload") == payload, "deployment identity or binding mismatch")
    statuses = reader.get(f"/deployments/{dep_id}/statuses?per_page=100")
    require(type(statuses) is list and 0 < len(statuses) < 100, "missing or incomplete status history")
    require(all(type(s) is dict and s.get("environment") == "github-pages"
                and s.get("creator", {}).get("id") == trusted["creator_id"]
                and positive(s.get("id")) for s in statuses), "untrusted status history")
    require(len({s["id"] for s in statuses}) == len(statuses)
            and all(a["id"] > b["id"] for a, b in zip(statuses, statuses[1:])), "ambiguous status history")
    states = [s.get("state") for s in statuses]
    require(all(s in ("success", "failure", "error", "pending", "queued", "in_progress") for s in states),
            "unknown deployment status")
    terminal = {"failure" if s == "error" else s for s in states if s in ("success", "failure", "error")}
    latest = "failure" if states[0] == "error" else states[0]
    require(latest in ("success", "failure") and terminal == {latest}, "unresolved or conflicting deployment")
    pages = reader.get("/pages/deployments/" + receipt["pages_deployment_id"])
    # Only explicitly recognized terminal Pages states qualify; unknown states block.
    require(pages.get("status") == {"success": "succeed", "failure": "deployment_failed"}[latest],
            "native Pages outcome missing or inconsistent")
    bound = {**intent, "deployment_id": dep_id}
    observation = {**bound, "mode": "authenticated-pages-observation", "status": latest,
                   "terminal": True, "conflicting": False}
    return assess(journal, expected, bound, observation)


def recover_from_checkpoint(journal, expected, store, checkpoint, checkpoint_hash, trusted, reader):
    """Inactive cross-run recovery using an independently pinned checkpoint.
    
    The checkpoint is trusted coordinator metadata, not a candidate artifact.
    No remote writes or deployment authorization are performed.
    """
    require(hexid(checkpoint_hash, 64) and digest(canonical(checkpoint)) == checkpoint_hash,
            "checkpoint digest mismatch")
    require(type(checkpoint) is dict and set(checkpoint) ==
            {"snapshot_head", "intent_sha256", "receipt_sha256", "mode"},
            "invalid checkpoint schema")
    require(checkpoint["mode"] == "inactive-recovery-checkpoint"
            and checkpoint["snapshot_head"] == expected, "checkpoint identity mismatch")
    pending_anchor(journal, expected)
    return inspect_outcome(journal, expected, store, checkpoint["intent_sha256"],
                           checkpoint["receipt_sha256"], trusted, reader)


def recovery_checkpoint(journal, expected, store, intent_hash, receipt_hash, trusted):
    """Prepare canonical checkpoint bytes for independently trusted retention."""
    store.read(journal, expected, intent_hash, receipt_hash, trusted)
    pending_anchor(journal, expected)
    record = {"snapshot_head": expected, "intent_sha256": intent_hash,
              "receipt_sha256": receipt_hash, "mode": "inactive-recovery-checkpoint"}
    return record, digest(canonical(record))


def retention_bundle(journal, expected, store, intent_hash, receipt_hash, trusted):
    """Canonical portable record for trusted cross-run retention; no remote writes."""
    checkpoint, anchor = recovery_checkpoint(
        journal, expected, store, intent_hash, receipt_hash, trusted)
    intent, receipt = store.read(journal, expected, intent_hash, receipt_hash, trusted)
    bundle = {"schema": 1, "checkpoint": checkpoint, "checkpoint_sha256": anchor,
              "intent": intent, "receipt": receipt}
    raw = canonical(bundle)
    return raw, digest(raw)


def recover_retained(journal, expected, raw, bundle_hash, checkpoint_hash, trusted, reader, *, observer=None):
    """Restore into a fresh private store only after independent digest verification.

    The trusted caller must retrieve bytes from durable storage and retain both
    anchors independently. Never trust anchors supplied by a candidate artifact.
    """
    require(type(raw) is bytes and len(raw) <= LIMIT and hexid(bundle_hash, 64)
            and digest(raw) == bundle_hash, "retention digest mismatch")
    bundle = json.loads(raw)
    require(type(bundle) is dict and set(bundle) ==
            {"schema", "checkpoint", "checkpoint_sha256", "intent", "receipt"}
            and type(bundle["schema"]) is int and bundle["schema"] == 1
            and canonical(bundle) == raw, "invalid retention bundle")
    checkpoint = bundle["checkpoint"]
    require(type(checkpoint) is dict and set(checkpoint) ==
            {"snapshot_head", "intent_sha256", "receipt_sha256", "mode"}
            and checkpoint["mode"] == "inactive-recovery-checkpoint"
            and checkpoint["snapshot_head"] == expected
            and hexid(checkpoint_hash, 64)
            and bundle["checkpoint_sha256"] == checkpoint_hash
            and digest(canonical(checkpoint)) == checkpoint_hash, "checkpoint binding mismatch")
    validate_intent(bundle["intent"], trusted, journal, expected)
    ih = digest(canonical(bundle["intent"]))
    validate_receipt(bundle["receipt"], ih)
    rh = digest(canonical(bundle["receipt"]))
    require(ih == checkpoint["intent_sha256"] and rh == checkpoint["receipt_sha256"],
            "retained record binding mismatch")
    with tempfile.TemporaryDirectory(prefix="trusted-recovery-") as directory:
        store = IntentStore(directory)
        require(store.create_intent(journal, expected, bundle["intent"], trusted) == ih,
                "restored intent mismatch")
        require(store.bind_submission(journal, expected, ih, bundle["receipt"], trusted) == rh,
                "restored receipt mismatch")
        if observer is not None:
            return observer(journal,expected,store,ih,rh,trusted,reader)
        return recover_from_checkpoint(journal, expected, store, checkpoint,
                                       checkpoint_hash, trusted, reader)


class RemoteRetention:
    """Inactive GitHub annotated-tag transport. Explicit token; never auto-invoked.

    A future trusted coordinator must authorize tag creation and independently
    retain the returned tag SHA and bundle/checkpoint digests. Tags do not
    expire like Actions artifacts, but deletion or replacement is detectable,
    not prevented by this client. No branch or deployment endpoint is writable.
    """
    def __init__(self, token):
        require(valid_credential(token),
                "credential required")
        self._token = token

    def _request(self, method, path, body=None):
        require((method == "POST" and path in ("/git/tags", "/git/refs")) or
                (method == "GET" and re.fullmatch(
                    r"/git/(?:tags/[0-9a-f]{40}|ref/tags/(?:preview-retention|preview-intent)/(?:[0-9a-f]{40}|disposition-[0-9a-f]{40}|native-[0-9a-f]{40}|outcome-[0-9a-f]{40}))", path)),
                "unexpected retention endpoint")
        conn = http.client.HTTPSConnection("api.github.com", timeout=30)
        try:
            conn.request(method, "/repos/" + REPO + path,
                         body=None if body is None else canonical(body),
                         headers={"Authorization": "Bearer " + self._token,
                                  "Accept": "application/vnd.github+json",
                                  "Content-Type": "application/json",
                                  "X-GitHub-Api-Version": "2022-11-28",
                                  "User-Agent": "ModernPhysics-inactive-retention"})
            response = conn.getresponse()
            require(response.status == (201 if method == "POST" else 200)
                    and not response.getheader("Link"), "retention request rejected or unresolved")
            raw = response.read(4 * LIMIT + 1)
            require(len(raw) <= 4 * LIMIT, "oversized retention response")
            return json.loads(raw)
        finally:
            conn.close()

    def retain(self, journal, expected, store, ih, rh, trusted):
        raw, anchor = retention_bundle(journal, expected, store, ih, rh, trusted)
        require(len(raw) <= LIMIT, "oversized retention bundle")
        name = "preview-retention/" + expected
        tag = self._request("POST", "/git/tags", {
            "tag": name, "message": raw.decode("utf-8"), "object": expected,
            "type": "commit", "tagger": {"name": "ModernPhysics retention",
                                          "email": "retention@invalid"}})
        sha = tag.get("sha")
        require(hexid(sha, 40), "invalid tag identity")
        pending_anchor(journal, expected)
        # POST create-ref is atomic and rejects an existing name; never PATCH.
        ref = self._request("POST", "/git/refs",
                            {"ref": "refs/tags/" + name, "sha": sha})
        require(ref.get("ref") == "refs/tags/" + name
                and ref.get("object", {}).get("sha") == sha
                and ref.get("object", {}).get("type") == "tag", "retention ref mismatch")
        require(self.retrieve(expected, sha, anchor) == raw, "retention readback mismatch")
        pending_anchor(journal, expected)
        return sha, anchor, json.loads(raw)["checkpoint_sha256"]

    def retrieve(self, expected, tag_sha, bundle_hash):
        require(hexid(expected, 40) and hexid(tag_sha, 40)
                and hexid(bundle_hash, 64), "independent retention identity required")
        name = "preview-retention/" + expected
        def check_ref():
            ref = self._request("GET", "/git/ref/tags/" + name)
            require(ref.get("ref") == "refs/tags/" + name
                    and ref.get("object", {}).get("sha") == tag_sha
                    and ref.get("object", {}).get("type") == "tag", "retention ref mismatch")
        check_ref()
        tag = self._request("GET", "/git/tags/" + tag_sha)
        require(tag.get("sha") == tag_sha and tag.get("tag") == name
                and tag.get("object", {}).get("sha") == expected
                and tag.get("object", {}).get("type") == "commit"
                and isinstance(tag.get("message"), str), "retention tag mismatch")
        raw = tag["message"].encode("utf-8")
        require(len(raw) <= LIMIT and digest(raw) == bundle_hash, "retention digest mismatch")
        check_ref()
        return raw

    def recover(self, journal, expected, tag_sha, bundle_hash, checkpoint_hash, trusted, reader):
        pending_anchor(journal, expected)
        raw = self.retrieve(expected, tag_sha, bundle_hash)
        return recover_retained(journal, expected, raw, bundle_hash,
                                checkpoint_hash, trusted, reader)
