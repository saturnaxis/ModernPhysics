"""Same-run artifact retrieval; never authorizes publication."""
import hashlib
import os
import re
import sys
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path
from urllib.parse import urlsplit
from trusted_preview import API, NoRedirect, api_json, extract
from verify_preview_roundtrip import check

DELAYS = (2, 4, 8, 16, 32)

def retry(operation, sleep=time.sleep):
    for attempt in range(len(DELAYS)+1):
        try:
            return operation()
        except urllib.error.HTTPError as exc:
            if exc.code not in (404, 408, 429, 500, 502, 503, 504) or attempt == len(DELAYS):
                raise RuntimeError("artifact retrieval HTTP failure: "+str(exc.code)) from None
        except (urllib.error.URLError, TimeoutError):
            if attempt == len(DELAYS):
                raise RuntimeError("artifact retrieval exhausted") from None
        sleep(DELAYS[attempt])

def validate(art, artifact_id, run_id, attempt, source, branch, expected):
    run = art.get("workflow_run", {})
    if (art.get("id") != artifact_id or art.get("expired") is not False
        or art.get("name") != f"preview-candidate-{run_id}-{attempt}"
        or run.get("id") != run_id or run.get("repository_id") != 487560633
        or run.get("head_repository_id") != 487560633
        or run.get("head_sha") != source or run.get("head_branch") != branch
        or not re.fullmatch(r"[0-9a-f]{64}", expected)
        or art.get("digest") != "sha256:"+expected):
        raise ValueError("artifact identity or digest mismatch")

def download(artifact_id, token, archive, expected):
    opener = urllib.request.build_opener(NoRedirect())
    req = urllib.request.Request(API+f"/actions/artifacts/{artifact_id}/zip",
                                 headers={"Authorization":"Bearer "+token})
    try:
        with opener.open(req, timeout=30):
            raise ValueError("expected signed redirect")
    except urllib.error.HTTPError as exc:
        if exc.code != 302:
            raise
        url = exc.headers["Location"]
    host = urlsplit(url)
    if (host.scheme != "https" or not host.hostname
        or not host.hostname.endswith(".blob.core.windows.net")
        or host.username or host.password):
        raise ValueError("unexpected artifact host")
    sha = hashlib.sha256()
    total = 0
    with opener.open(url, timeout=60) as response, archive.open("wb") as out:
        while chunk := response.read(1024*1024):
            total += len(chunk)
            if total > 512*1024*1024:
                raise ValueError("archive too large")
            sha.update(chunk)
            out.write(chunk)
    if sha.hexdigest() != expected:
        raise ValueError("archive digest mismatch")

def main(original, destination):
    artifact_id = int(os.environ["ARTIFACT_ID"])
    run_id = int(os.environ["GITHUB_RUN_ID"])
    attempt = int(os.environ["GITHUB_RUN_ATTEMPT"])
    source = os.environ["GITHUB_SHA"]
    branch = os.environ["GITHUB_REF_NAME"]
    expected = os.environ["ARTIFACT_DIGEST"].removeprefix("sha256:")
    token = os.environ["GH_TOKEN"]
    art = retry(lambda: api_json(f"/actions/artifacts/{artifact_id}", token))
    validate(art, artifact_id, run_id, attempt, source, branch, expected)
    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp)/"candidate.zip"
        retry(lambda: download(artifact_id, token, archive, expected))
        extract(archive, destination)
        check(original, destination)

if __name__ == "__main__":
    main(*sys.argv[1:])
