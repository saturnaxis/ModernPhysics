"""Inactive production bootstrap: retain exact historical Pages bytes, never deploy."""
import json
import os
import shutil
import stat
import tarfile
import tempfile
import zipfile
from pathlib import Path, PurePosixPath
from publish_preview import canonical, digest, identity, inventory, verify
from retrieve_preview_candidate import download, retry
from trusted_preview import api_json

RUN = 52646799323
ARTIFACT = 18197162870
SOURCE = "af6841227f96de57984c25511c2f72a4aa67c3b1"
VERSION = "1.3.07.04.09"
SHA = "2a9105b723bf7bef367cf1d9a84e7460bc9a1ffcabbd370d7d59689f90e3ddc3"

def unpack(archive, root):
    root = Path(root)
    root.mkdir()
    with zipfile.ZipFile(archive) as z:
        entries = z.infolist()
        if len(entries) != 1 or entries[0].filename != "artifact.tar" or entries[0].file_size > 1024**3:
            raise ValueError("unexpected Pages archive")
        with z.open(entries[0]) as stream, tarfile.open(fileobj=stream, mode="r|*") as tar:
            seen = set()
            total = 0
            for m in tar:
                p = PurePosixPath(m.name)
                if p.is_absolute() or ".." in p.parts or "\\" in m.name or any(x.casefold() in (".git","preview") for x in p.parts):
                    raise ValueError("unsafe production path")
                name = p.as_posix()
                if name == "." and m.isdir():
                    continue
                if name.casefold() in seen or not (m.isdir() or m.isfile()):
                    raise ValueError("unsafe or duplicate production entry")
                seen.add(name.casefold())
                total += m.size
                if total > 1024**3 or len(seen)>20000:
                    raise ValueError("production archive limits")
                dest = root / name
                if m.isdir():
                    dest.mkdir(parents=True, exist_ok=True)
                else:
                    dest.parent.mkdir(parents=True, exist_ok=True)
                    with tar.extractfile(m) as src, dest.open("xb") as out:
                        shutil.copyfileobj(src,out)
    return inventory(root)

def bootstrap(output, token):
    run = retry(lambda: api_json(f"/actions/runs/{RUN}",token))
    art = retry(lambda: api_json(f"/actions/artifacts/{ARTIFACT}",token))
    wr = art.get("workflow_run",{})
    if (run.get("id") != RUN or run.get("head_sha") != SOURCE or run.get("head_branch") != "main"
        or run.get("path") != ".github/workflows/pages.yml" or run.get("conclusion") != "success"
        or art.get("id") != ARTIFACT or art.get("name") != "github-pages" or art.get("expired") is not False
        or art.get("digest") != "sha256:"+SHA or wr.get("id") != RUN or wr.get("head_sha") != SOURCE
        or wr.get("repository_id") != 487560633 or wr.get("head_repository_id") != 487560633):
        raise ValueError("historical production evidence mismatch")
    output = Path(output)
    output.mkdir()
    archive = output/"production.zip"
    retry(lambda: download(ARTIFACT,token,archive,SHA))
    files = unpack(archive,output/"production")
    if len(files) != 325:
        raise ValueError("historical production inventory count mismatch")
    record = identity(SOURCE,VERSION,files)
    anchor = digest(canonical(record))
    verify(output/"production",record,anchor)
    (output/"manifest.json").write_bytes(canonical(record))
    (output/"evidence.json").write_bytes(canonical(dict(run=RUN,artifact=ARTIFACT,archive_sha256=SHA,manifest_sha256=anchor,publication_authorized=False)))
    print("Historical production bytes retained:",len(files),anchor)

if __name__ == "__main__":
    import sys
    bootstrap(sys.argv[1],os.environ["GH_TOKEN"])
