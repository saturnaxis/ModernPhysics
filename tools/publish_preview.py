"""Offline publication assembly only. No Git writes or Pages deployment."""
import hashlib
import json
import re
import shutil
from pathlib import Path
import tempfile

def digest(data):
    return hashlib.sha256(data).hexdigest()

def inventory(root):
    root = Path(root)
    if root.is_symlink() or not root.is_dir():
        raise ValueError("missing or unsafe snapshot")
    result = {}
    seen = set()
    for path in sorted(root.rglob("*")):
        name = path.relative_to(root).as_posix()
        if path.is_symlink() or any(p.casefold() == ".git" for p in Path(name).parts):
            raise ValueError("unsafe snapshot path")
        if name.casefold() in seen:
            raise ValueError("case collision")
        seen.add(name.casefold())
        if path.is_file():
            result[name] = digest(path.read_bytes())
        elif not path.is_dir():
            raise ValueError("nonregular snapshot entry")
    if "home.html" not in result:
        raise ValueError("missing home.html")
    return result

def identity(source, version, files):
    if not re.fullmatch(r"[0-9a-f]{40}", source):
        raise ValueError("invalid source")
    if not re.fullmatch(r"1\.(?:[1-9]|1[0-2])\.\d{2}(?:\.\d{2}){0,4}", version):
        raise ValueError("invalid version")
    return {"source": source, "version": version, "files": files}

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()

def verify(root, record, expected):
    if digest(canonical(record)) != expected:
        raise ValueError("untrusted manifest")
    if record != identity(record["source"], record["version"], inventory(root)):
        raise ValueError("snapshot mismatch")

def assemble(production, production_record, production_anchor,
             preview, preview_record, preview_anchor, output):
    """Both anchors must come from independently trusted publication evidence.
    The caller must hold the shared publication lock. Never modify input trees.
    """
    production, preview, output = map(Path, (production, preview, output))
    verify(production, production_record, production_anchor)
    verify(preview, preview_record, preview_anchor)
    if any(p.split("/")[0].casefold() == "preview" for p in production_record["files"]):
        raise ValueError("reserved production path")
    if (production / "preview").exists():
        raise ValueError("reserved production directory")
    if output.exists() or output.is_symlink():
        raise ValueError("output must not exist")
    for root in (production, preview):
        if output.resolve().is_relative_to(root.resolve()):
            raise ValueError("output overlaps input")
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        site = Path(tmp) / "site"
        shutil.copytree(production, site)
        shutil.copytree(preview, site / "preview")
        expected = dict(production_record["files"])
        expected.update({"preview/" + k: v for k, v in preview_record["files"].items()})
        if inventory(site) != expected:
            raise ValueError("combined bytes mismatch")
        site.rename(output)
    return expected
