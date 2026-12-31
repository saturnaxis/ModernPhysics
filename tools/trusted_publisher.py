"""Disabled trusted preview coordinator, never submits a Pages deployment.

Only an independently reviewed publisher checkout and approval can call these
primitives. Development CI runs offline fixtures; no live write is enabled.
"""
import contextlib
import fcntl
import hashlib
import json
import os
from pathlib import Path
import tarfile
import zipfile

from authoritative_reconciliation import PRODUCTION_ANCHOR, pending_anchor
from deployment_evidence import (BOOTSTRAP, LIMIT, IntentStore, RemoteRetention,
                                 hexid, positive, require, validate_intent)
from preview_integration import prepare_snapshot, check_run, recover
from preview_transaction import ZERO, validate_coverage
from publish_preview import canonical, digest, inventory, verify
from retrieve_preview_candidate import download, validate
from trusted_preview import BRANCH, api_json, extract

ACTIVATED = False
WORKFLOW_ID = 473762533
REPOSITORY_ID = 487560633
ROOT = Path(__file__).resolve().parent
STAGES = {"source", "scientific", "clean", "build", "thebe", "rendered", "browser"}


@contextlib.contextmanager
def publication_lock(path):
    """Local rehearsal lock; hosted shared concurrency is additionally required."""
    fd = os.open(path, os.O_CREAT | os.O_RDWR | os.O_NOFOLLOW, 0o600)
    try:
        fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield
    finally:
        os.close(fd)


def require_full(report, source):
    manifests = json.loads((ROOT / "preflight_suites.json").read_text())
    browsers = json.loads((ROOT / "browser_suites.json").read_text())
    validate_coverage(report, source, manifests, browsers)
    expected = {k: manifests[k] for k in ("source", "scientific", "rendered")}
    expected.update(browser=browsers, build=True)
    require(report["plan"] == expected and
            [len(expected[k]) for k in ("source", "scientific", "rendered", "browser")] ==
            [12, 35, 13, 20], "all 80 exact commands required")
    require(report.get("auto_scope") == "comprehensive" and report.get("clean") is True,
            "comprehensive clean evidence required")
    stages = report["stages"]
    require(len(stages) == len(STAGES) and {s["name"] for s in stages} == STAGES and
            all(s.get("status") == "passed" and type(s.get("exit_code")) is int
                and s["exit_code"] == 0 for s in stages), "failed or incomplete stages")


def candidate_metadata(approval, run, artifact):
    """Approval is supplied by the trusted operator, not the candidate archive."""
    require(set(approval) == {"source", "run_id", "attempt", "artifact_id", "sha256"},
            "exact approved candidate required")
    source = approval["source"]
    require(hexid(source, 40) and hexid(approval["sha256"], 64) and
            all(positive(approval[k]) for k in ("run_id", "attempt", "artifact_id")),
            "invalid approval identity")
    require(run.get("id") == approval["run_id"] and run.get("run_attempt") == approval["attempt"]
            and run.get("path") == ".github/workflows/focused-development.yml"
            and run.get("repository", {}).get("id") == REPOSITORY_ID
            and run.get("head_repository", {}).get("id") == REPOSITORY_ID,
            "untrusted run identity")
    require(check_run(run, artifact, source, BRANCH, WORKFLOW_ID) == approval["sha256"],
            "unapproved archive")
    validate(artifact, approval["artifact_id"], approval["run_id"], approval["attempt"],
             source, BRANCH, approval["sha256"])


def inspect_approved(approval, token, work):
    """Authenticated read-only inspection; never execute downloaded code."""
    work = Path(work)
    work.mkdir()
    run_path = f'/actions/runs/{approval["run_id"]}'
    artifact_path = f'/actions/artifacts/{approval["artifact_id"]}'
    def check():
        candidate_metadata(approval, api_json(run_path, token), api_json(artifact_path, token))
    check()
    archive = work / "candidate.zip"
    download(approval["artifact_id"], token, archive, approval["sha256"])
    record = extract(archive, work / "candidate")
    require(record["source"] == approval["source"], "candidate source mismatch")
    require_full(json.loads((work / "candidate/validation.json").read_bytes()), approval["source"])
    check()  # reject a rerun or replaced metadata during retrieval
    return record


def stage(journal, expected, production, production_record, candidate, record, tx, lock_path):
    """Prepare only a fresh local pending transaction under a pinned head lease.

    A pending bootstrap is never adopted, overwritten, or inferred successful.
    A nonempty baseline needs separate authoritative continuation support.
    """
    with publication_lock(lock_path):
        require(journal.head() == expected, "stale snapshot head")
        require(expected == ZERO, "existing snapshot requires authoritative resolution")
        verify(production, production_record, PRODUCTION_ANCHOR)
        require(len(production_record["files"]) == 325, "production inventory mismatch")
        anchor = prepare_snapshot(tx, production, production_record, PRODUCTION_ANCHOR,
                                  candidate, record, digest(canonical(record)))
        require(recover(tx, anchor, None) == "reconcile", "transaction mismatch")
        head = journal.prepare(expected, tx, anchor)
        require(pending_anchor(journal, head) == anchor, "pending binding mismatch")
        return head, anchor


def prepare_approved(journal, expected, production, production_record, approval, token, work, lock_path):
    """End-to-end read-only candidate verification and locally leased staging."""
    work = Path(work)
    work.mkdir()
    record = inspect_approved(approval, token, work / "inspection")
    return stage(journal, expected, production, production_record,
                 work / "inspection/candidate/html", record, work / "transaction", lock_path)


def verify_combined_archive(archive, expected_hash, files):
    """Strict Pages artifact fixture: ZIP containing exactly artifact.tar.

    Independently check the archive digest and every regular file, with bounded
    expansion. No extraction or execution. Actual API contract is a hosted gate.
    """
    archive = Path(archive)
    require(archive.stat().st_size <= 512 * 1024**2 and hexid(expected_hash, 64),
            "invalid archive size or digest")
    with archive.open("rb") as f:
        require(hashlib.file_digest(f, "sha256").hexdigest() == expected_hash, "archive digest mismatch")
    seen = {}
    with zipfile.ZipFile(archive) as z:
        require(z.namelist() == ["artifact.tar"], "unexpected archive entries")
        info = z.getinfo("artifact.tar")
        require(info.file_size <= 1024**3, "archive expansion limit")
        with z.open(info) as data, tarfile.open(fileobj=data, mode="r|") as tar:
            count = 0
            total = 0
            names = set()
            for member in tar:
                count += 1
                total += member.size
                require(count <= 20000 and total <= 1024**3, "tar limits")
                name = member.name.removeprefix("./").rstrip("/")
                if name in ("", ".") and member.isdir():
                    continue
                require(name and not name.startswith("/") and "\\" not in name
                        and all(p not in ("", ".", "..") and p.casefold() != ".git"
                                for p in name.split("/"))
                        and name.casefold() not in names, "unsafe or duplicate tar path")
                names.add(name.casefold())
                if member.isdir():
                    continue
                require(member.isreg() and name in files, "unexpected tar entry")
                with tar.extractfile(member) as f:
                    seen[name] = hashlib.file_digest(f, "sha256").hexdigest()
    require(seen == files, "combined artifact byte mismatch")


def combined_metadata(intent, trusted, run, art, *, status="in_progress"):
    repository = {"id": REPOSITORY_ID}
    require(run.get("id") == intent["run_id"] and run.get("run_attempt") == intent["run_attempt"]
            and run.get("head_sha") == trusted["publisher_sha"] and run.get("head_branch") == "main"
            and run.get("repository", {}).get("id") == repository["id"]
            and run.get("head_repository", {}).get("id") == repository["id"]
            and run.get("workflow_id") == trusted["workflow_id"]
            and run.get("path") == trusted["workflow_path"]
            and trusted.get("event","workflow_dispatch") in ("workflow_dispatch","workflow_run")
            and run.get("event") == trusted.get("event","workflow_dispatch") and run.get("status") == status,
            "publisher context mismatch")
    arun = art.get("workflow_run", {})
    require(art.get("id") == intent["artifact_id"] and art.get("name") == intent["artifact_name"]
            and art.get("expired") is False and art.get("digest") == "sha256:" + intent["artifact_sha256"]
            and arun.get("id") == intent["run_id"] and arun.get("head_sha") == intent["publisher_sha"]
            and arun.get("head_branch") == "main" and arun.get("repository_id") == REPOSITORY_ID
            and arun.get("head_repository_id") == REPOSITORY_ID, "combined artifact identity mismatch")


def pre_submission(journal, head, store, intent, trusted, token, work):
    """Read back exact combined archive before creating a durable local intent."""
    validate_intent(intent, trusted, journal, head)
    record = json.loads(journal.git("show", head + ":publication.json"))
    def check():
        combined_metadata(intent, trusted, api_json(f'/actions/runs/{intent["run_id"]}', token),
                          api_json(f'/actions/artifacts/{intent["artifact_id"]}', token))
    check()
    work = Path(work)
    work.mkdir()
    archive = work / "combined.zip"
    download(intent["artifact_id"], token, archive, intent["artifact_sha256"])
    verify_combined_archive(archive, intent["artifact_sha256"], record["site"])
    check()
    return store.create_intent(journal, head, intent, trusted)


def pre_intent_bundle(journal, head, intent, trusted, ih, approval):
    validate_intent(intent, trusted, journal, head)
    require(hexid(ih, 64) and digest(canonical(intent)) == ih, "intent digest mismatch")
    require(type(approval) is dict and set(approval) == {"source", "run_id", "attempt", "artifact_id", "sha256"}
            and hexid(approval["source"], 40) and hexid(approval["sha256"], 64)
            and all(positive(approval[k]) for k in ("run_id", "attempt", "artifact_id")),
            "independent candidate approval required")
    record = json.loads(journal.git("show", head + ":publication.json"))
    require(record["preview"]["source"] == approval["source"], "approved candidate source mismatch")
    return canonical({"schema": 1, "mode": "pre-submission-intent",
                      "snapshot_head": head, "intent_sha256": ih, "intent": intent,
                      "candidate_approval": approval})


def recover_pre_intent(journal, head, raw, bundle_hash, ih, trusted, store, approval):
    require(type(raw) is bytes and len(raw) <= LIMIT and hexid(bundle_hash, 64) and
            digest(raw) == bundle_hash, "pre-intent retention digest mismatch")
    bundle = json.loads(raw)
    require(bundle == {"schema": 1, "mode": "pre-submission-intent", "snapshot_head": head,
                       "intent_sha256": ih, "intent": bundle.get("intent"),
                       "candidate_approval": approval} and
            canonical(bundle) == raw, "invalid pre-intent bundle")
    require(pre_intent_bundle(journal, head, bundle["intent"], trusted, ih, approval) == raw,
            "pre-intent binding mismatch")
    require(store.create_intent(journal, head, bundle["intent"], trusted) == ih, "restore mismatch")
    return {"publication_authorized": False, "status": "unresolved-pre-submission",
            "snapshot_head": head, "intent_sha256": ih}


class PreIntentRetention(RemoteRetention):
    """Separate create-only namespace; live writes disabled in this release."""
    def retain_intent(self, journal, head, store, ih, trusted, approval):
        require(ACTIVATED, "live retention disabled")
        raw = pre_intent_bundle(journal, head, store._load(head, "intent", ih), trusted, ih, approval)
        name = "preview-intent/" + head
        tag = self._request("POST", "/git/tags", {"tag": name, "message": raw.decode(),
                            "object": head, "type": "commit", "tagger":
                            {"name": "ModernPhysics intent", "email": "intent@invalid"}})
        sha = tag.get("sha")
        require(hexid(sha, 40), "invalid tag SHA")
        pending_anchor(journal, head)
        ref = self._request("POST", "/git/refs", {"ref": "refs/tags/" + name, "sha": sha})
        self._check_ref(ref, name, sha)
        require(self.read_intent(head, sha, digest(raw)) == raw, "intent readback mismatch")
        pending_anchor(journal, head)
        return sha, digest(raw)

    @staticmethod
    def _check_ref(ref, name, sha):
        require(ref.get("ref") == "refs/tags/" + name and
                ref.get("object", {}).get("sha") == sha and
                ref.get("object", {}).get("type") == "tag", "intent ref mismatch")

    def read_intent(self, head, tag_sha, bundle_hash):
        require(hexid(head, 40) and hexid(tag_sha, 40) and hexid(bundle_hash, 64),
                "independent intent anchors required")
        name = "preview-intent/" + head
        path = "/git/ref/tags/" + name
        self._check_ref(self._request("GET", path), name, tag_sha)
        tag = self._request("GET", "/git/tags/" + tag_sha)
        require(tag.get("sha") == tag_sha and tag.get("tag") == name and
                tag.get("object", {}).get("sha") == head and
                tag.get("object", {}).get("type") == "commit" and
                isinstance(tag.get("message"), str), "intent tag mismatch")
        raw = tag["message"].encode()
        require(len(raw) <= LIMIT and digest(raw) == bundle_hash, "intent retention mismatch")
        self._check_ref(self._request("GET", path), name, tag_sha)
        return raw


def deployment_gate(*args, **kwargs):
    """No privileged publication from a development checkout, even with inputs."""
    raise RuntimeError("Preview deployment disabled; trusted hosted activation required")
