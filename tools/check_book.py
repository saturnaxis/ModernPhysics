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
    if not re.fullmatch(r"1\.(?:[1-9]|1[0-2])\.\d{2}(?:\.\d{2}){0,4}", version):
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
        self.links = set()
        self.script = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "a" and a.get("href"):
            self.links.add(a["href"])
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
    errors = []
    for attrs, body in scripts:
        src = urlsplit(attrs.get("src", "")).path.lower()
        if "thebe" in src or "thebe" in attrs.get("type", "").lower() or (attrs.get("type", "") in ("", "text/javascript", "application/javascript", "module") and re.search(r"\b(?:THEBE_JS_URL|thebe_selector(?:_input|_output)?)\b", body)):
            errors.append("Unexpected Thebe initialization in Colab-only book")
    return errors


def launch_errors(parsed, name, notebook, page, html):
    errors = []
    urls = [urlsplit(link) for link in parsed.links]
    if any(u.hostname == "mybinder.org" or (u.hostname or "").endswith(".mybinder.org") for u in urls):
        errors.append("Unexpected Binder launch link")
    if notebook:
        expected = "/github/saturnaxis/ModernPhysics/blob/main/" + name + ".ipynb"
        if not any(u.scheme == "https" and u.hostname == "colab.research.google.com" and unquote(u.path) == expected for u in urls):
            errors.append("Missing correct Colab notebook launch link")
        target = (html / "_sources" / (name + ".ipynb")).resolve()
        if not target.is_file() or not any(local_path(page.parent, link, html) == target for link in parsed.links if urlsplit(link).path.endswith(".ipynb")):
            errors.append("Missing notebook source download")
    return errors


def local_path(base, value, root):
    url = urlsplit(value)
    if url.scheme or url.netloc or not url.path or url.path.startswith("/"):
        return None
    p = (base / unquote(url.path)).resolve()
    if not p.is_relative_to(root.resolve()):
        raise ValueError(f"Path outside book: {value}")
    return p


def verify_watch_alignment_css(css):
    """Keep the two accepted video-specific theme overrides independently scoped."""
    expected = [
        "display: block !important",
        "float: none !important",
        "margin-inline: auto !important",
        "width: min(100%, 720px) !important",
        "max-width: 100% !important",
        "height: auto !important",
        "aspect-ratio: 16 / 9",
    ]
    for video_id in ("JUJPyQtoB5E", "aFLnOglBxDk"):
        selector = f'.bd-content .admonition.tip iframe[src="https://www.youtube.com/embed/{video_id}"]'
        assert css.count(selector) == 1, f"Missing or duplicate scoped Watch override: {video_id}"
        match = re.search(r"(?m)^" + re.escape(selector) + r"\s*\{([^{}]+)\}", css)
        assert match, f"Watch override is not independently scoped: {video_id}"
        declarations = [part.strip() for part in match.group(1).split(";") if part.strip()]
        assert declarations == expected, f"Watch alignment or containment declarations changed: {video_id}"


def verify_presentation_contract(css):
    """Check accepted static declarations, not browser-computed geometry."""
    rules = {
    ".bd-content figure": [
        "max-width: 100%",
        "margin-left: auto",
        "margin-right: auto"
    ],
    ".bd-content figure img": [
        "max-height: 60vh",
        "width: auto"
    ],
    ".bd-content figure.etamu-tabbed-figure img.etamu-fit-figure": [
        "display: block",
        "width: auto",
        "height: auto",
        "max-width: 100%",
        "max-height: 60vh",
        "object-fit: contain",
        "margin-inline: auto"
    ],
    ".bd-content figure img.custom-wide-figure": [
        "width: min(100%, 900px)",
        "height: auto",
        "max-height: none",
        "display: block",
        "margin-left: auto",
        "margin-right: auto"
    ],
    ".bd-content figure img.custom-tall-figure": [
        "max-height: 650px !important",
        "width: auto !important",
        "max-width: 100% !important",
        "display: block",
        "margin-left: auto",
        "margin-right: auto"
    ],
    ".video-container": [
        "position: relative",
        "width: 100%",
        "max-width: 100%",
        "aspect-ratio: 16 / 9",
        "margin: 1em auto"
    ],
    ".video-container iframe": [
        "position: absolute",
        "inset: 0",
        "width: 100%",
        "height: 100%",
        "border: 0",
        "display: block"
    ],
    ".pronunciation-widget": [
        "display: flex",
        "align-items: center",
        "flex-wrap: wrap",
        "gap: 0.4rem",
        "margin: 0.5rem 0 1rem 0"
    ]
}
    # Strip comments; reject duplicate or altered exact selectors.
    clean = re.sub(r"/\*.*?\*/", "", css, flags=re.S)
    for selector, expected in rules.items():
        matches = re.findall(r"(?m)^\s*" + re.escape(selector) + r"\s*\{([^{}]+)\}", clean)
        if len(matches) != 1:
            raise ValueError(f"Missing or duplicate presentation rule: {selector}")
        actual = [part.strip() for part in matches[0].split(";") if part.strip()]
        if actual != expected:
            raise ValueError(f"Presentation declarations changed: {selector}")
    verify_watch_alignment_css(css)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path)
    parser.add_argument("--report", type=Path)
    parser.add_argument("--notes", action="store_true")
    args = parser.parse_args()
    errors = []
    pages = []
    videos = {}
    notebooks = set()
    try:
        notes = release_notes()
        if args.notes:
            print(notes)
            return
        import yaml
        from check_classical_collapse import verify_source, verify_rendered
        verify_source()
        from check_franck_hertz_video import verify_source as verify_fh_source, verify_rendered as verify_fh_rendered
        verify_fh_source()
        verify_presentation_contract((ROOT / "_static/custom.css").read_text())
        config = yaml.safe_load((ROOT / "_config.yml").read_text())
        launch = config["launch_buttons"]
        if launch.get("thebe") is not False or launch.get("binderhub_url") != "" or launch.get("colab_url") != "https://colab.research.google.com":
            errors.append("Invalid Colab-only launch configuration")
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
                notebooks.add(name)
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
                errors.extend(f"{name}: {error}" for error in launch_errors(parsed, name, name in notebooks, p, html))
                for value in parsed.paths:
                    asset = local_path(p.parent, value, html)
                    if asset is not None and not asset.is_file():
                        errors.append(f"Missing rendered media {name}: {value}")
                for value in videos.get(name, set()) - parsed.videos:
                    errors.append(f"Expected video absent from rendered {name}: {value}")
            verify_rendered(html)
            verify_fh_rendered(html)
            verify_presentation_contract((html / "_static/custom.css").read_text())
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
