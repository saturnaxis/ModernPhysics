"""Check active source structure and built media without touching notebooks."""
import argparse
import json
from pathlib import Path
import re
from html.parser import HTMLParser
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


def release_notes():
    version = (ROOT / "VERSION").read_text().strip()
    if not re.fullmatch(r"1\.(?:[1-9]|1[0-2])\.\d{2}(?:\.\d{2})?", version):
        raise ValueError(f"Invalid VERSION: {version}")
    log = (ROOT / "Design/CHANGELOG.md").read_text()
    # Match the exact version, with an optional GitHub-ready descriptive title.
    # A legacy version-only heading still works; a subrelease is not its parent.
    heading = r"^## v" + re.escape(version) + r"(?:[ \t]+—[ \t]+[^\s][^\r\n]*)?[ \t]*\r?\n"
    matches = re.findall(heading + r"(.*?)(?=^## |\Z)", log, re.M | re.S)
    if len(matches) != 1 or not matches[0].strip():
        raise ValueError("VERSION requires exactly one matching changelog section")
    return matches[0].strip()


def entries(node):
    if isinstance(node, dict):
        for key, value in node.items():
            if key in ("root", "file"):
                yield value
            else:
                yield from entries(value)
    elif isinstance(node, list):
        for item in node:
            yield from entries(item)


class Media(HTMLParser):
    def __init__(self):
        super().__init__()
        self.paths = set()
        self.videos = set()
        self.scripts = []
        self.script = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "script":
            self.script = [a, ""]
        for name in ("src", "poster"):
            if tag not in ("video", "source", "iframe", "img", "script"):
                continue
            value = a.get(name)
            if value:
                self.paths.add(value)
                if tag == "video" or tag == "source" and value.endswith(".mp4"):
                    if name == "src":
                        self.videos.add(value)


    def handle_data(self, data):
        if self.script is not None:
            self.script[1] += data

    def handle_endtag(self, tag):
        if tag == "script" and self.script is not None:
            self.scripts.append(self.script)
            self.script = None


def script_errors(scripts):
    declarations = sum(len(re.findall(r"\bconst\s+THEBE_JS_URL\s*=", body))
                       for attrs, body in scripts if not attrs.get("src") and attrs.get("type", "") in ("", "text/javascript", "application/javascript"))
    loaders = sum(urlsplit(attrs.get("src", "")).path.endswith("/sphinx-thebe.js") or urlsplit(attrs.get("src", "")).path == "sphinx-thebe.js" for attrs, body in scripts)
    errors = []
    if declarations > 1 or loaders > 1:
        errors.append(f"Duplicate Thebe initialization: {declarations} declarations, {loaders} loaders")
    if (declarations or loaders) and (declarations != 1 or loaders != 1):
        errors.append("Incomplete or conflicting Thebe initialization")
    return errors


def local_path(base, value, root):
    url = urlsplit(value)
    if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
        return None
    p = (base / unquote(url.path)).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError(f"Path outside book: {value}")
    return p


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--notes", action="store_true")
    args = parser.parse_args()
    errors = []
    pages = []
    videos = {}
    try:
        notes = release_notes()
        if args.notes:
            print(notes)
            return
        import yaml
        toc = yaml.safe_load((ROOT / "_toc.yml").read_text())
        for name in entries(toc):
            candidates = [ROOT / (name + ext) for ext in (".ipynb", ".md")]
            sources = [p for p in candidates if p.is_file()]
            if len(sources) != 1:
                errors.append(f"Expected one source for {name}: {sources}")
                continue
            pages.append(name)
            source = sources[0]
            if source.suffix == ".ipynb":
                nb = json.loads(source.read_text())
                if nb.get("nbformat") != 4 or not isinstance(nb.get("cells"), list):
                    errors.append(f"Invalid notebook structure: {source}")
                texts = ["".join(c["source"]) for c in nb["cells"]]
                for i, c in enumerate(nb["cells"], 1):
                    if any(o.get("output_type") == "error" for o in c.get("outputs", [])):
                        errors.append(f"Stored cell error: {name} cell {i}")
            else:
                texts = [source.read_text()]
            expected = set()
            for content in texts:
                for value in re.findall(r'(?:src|poster)=["\']([^"\']+)["\']', content):
                    if "{" in value or "}" in value:
                        continue
                    p = local_path(source.parent, value, ROOT)
                    if p is not None and not p.is_file():
                        errors.append(f"Missing source asset {name}: {value}")
                    if p is not None and value.endswith(".mp4"):
                        expected.add(value)
                # Chapter 3 builds the two pair videos through a filename helper.
                for stem in re.findall(r'pair_video\(["\']([^"\']+)["\']', content):
                    for directory, suffix in (("videos", ".mp4"), ("images", "_final.png")):
                        asset = f"../_static/{directory}/{stem}{suffix}"
                        p = local_path(source.parent, asset, ROOT)
                        if not p.is_file():
                            errors.append(f"Missing pair asset: {asset}")
                        if suffix == ".mp4":
                            expected.add(asset)
            videos[name] = expected
        if args.html:
            html = args.html.resolve()
            for name in ["index", *pages]:
                p = html / (name + ".html")
                if not p.is_file() or p.stat().st_size == 0:
                    errors.append(f"Missing rendered page: {p}")
                    continue
                parsed = Media()
                parsed.feed(p.read_text(encoding="utf8"))
                errors.extend(f"{name}: {error}" for error in script_errors(parsed.scripts))
                for value in parsed.paths:
                    asset = local_path(p.parent, value, html)
                    if asset is not None and not asset.is_file():
                        errors.append(f"Missing rendered media {name}: {value}")
                for value in videos.get(name, set()) - parsed.videos:
                    errors.append(f"Expected video absent from rendered {name}: {value}")
            (html / "version.json").write_text(json.dumps({"version": (ROOT / "VERSION").read_text().strip()}, indent=2) + "\n")
    except Exception as exc:
        errors.append(f"{type(exc).__name__}: {exc}")
    result = {"pages": pages, "expected_videos": {k: sorted(v) for k, v in videos.items()}, "errors": errors}
    if args.report:
        args.report.write_text(json.dumps(result, indent=2) + "\n")
    print(f"Checked {len(pages)} active pages; {len(errors)} error(s).")
    for error in errors:
        print(error)
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
