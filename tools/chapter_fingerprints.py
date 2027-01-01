"""Shadow-only dependency and runtime evidence; never a promotion receipt."""
import argparse
import importlib.metadata
import json
import platform
import subprocess
import sys
from pathlib import Path
from chapter_certification import digest, canonical, fingerprint
from chapter_inventory import collect, CHAPTERS

ASSETS = {
    "_static/blackbody-radiation-v1.3.html": "Chapter_3",
    "_static/compton-scattering.html": "Chapter_3",
    "_static/hydrogen-spectral-series.html": "Chapter_3",
    "_static/photoelectric-effect.html": "Chapter_3",
    "_static/moseley-interactive.html": "Chapter_4",
    "_static/rutherford-detector-interactive.html": "Chapter_4",
    "_static/rutherford-interactive.html": "Chapter_4",
    "_static/videos/ClassicalAtomicCollapse.mp4": "Chapter_4",
    "_static/images/ClassicalAtomicCollapse-poster.png": "Chapter_4",
    "_static/references/Franck-Hertz-Experiment-VH1914.pdf": "Chapter_4",
}
METADATA = {"Design/CHAPTER04_DEPENDENCY_INVENTORY_v1.3.07.06.06.01.md",
            "Design/CHAPTER04_CERTIFICATION_v1.3.07.06.05.md"}
COMPONENTS = {"_static/custom.css", "_static/audio-player.css",
              "_static/audio-player.js", "_static/code-wrap.css",
              "_static/code-wrap.js", "_static/init-plyr.js",
              "_static/etamu-contents-layout.css", "_static/etamu-reading-metadata.css",
              "_static/etamu-rutherford-frame.js"}

def classify(path):
    first = path.split("/")[0]
    if first in CHAPTERS:
        return "chapter", first
    if path in ASSETS:
        return "asset_candidate", ASSETS[path]
    if path in METADATA:
        return "metadata_candidate", None
    if path in COMPONENTS:
        return "component", None
    return "global_or_unresolved", None

def rendered(root, chapter):
    root = Path(root)
    pages = sorted((root/chapter).glob("*.html"))
    if not pages:
        raise ValueError("Missing rendered chapter: " + chapter)
    # Raw bytes intentionally retain all metadata. No unsafe normalization.
    paths = [p.relative_to(root).as_posix() for p in pages]
    paths += [p.relative_to(root).as_posix() for p in (root/"_static").rglob("*") if p.is_file()]
    return fingerprint(root, paths)

def runtime():
    from playwright.sync_api import sync_playwright
    packages = sorted((d.metadata["Name"], d.version) for d in importlib.metadata.distributions())
    with sync_playwright() as p:
        browser = p.chromium.launch()
        try:
            version = browser.version
        finally:
            browser.close()
        executable = Path(p.chromium.executable_path)
        chromium = digest(executable.read_bytes())
    return {"python": sys.version, "platform": platform.platform(),
            "packages": packages, "node": subprocess.check_output(["node","--version"], text=True).strip(),
            "chromium_version": version, "chromium_sha256": chromium}

def report(root, html, runtime_info):
    inventory = collect(root)
    paths = sorted({p for item in inventory.values() for p in item["dependencies"]})
    classifications = {p: classify(p) for p in paths}
    result = {}
    for chapter, item in inventory.items():
        source = fingerprint(root, item["dependencies"])
        output = rendered(html, chapter)
        result[chapter] = {"source_files": source, "rendered_files": output,
                           "source_sha256": digest(canonical(source)),
                           "rendered_sha256": digest(canonical(output)),
                           "runtime_sha256": digest(canonical(runtime_info)),
                           "browser": item["browser"],
                           "certifiable": False,
                           "unresolved": ["asset consumer completeness", "MyST and dynamic references",
                                          "external resources", "rendered metadata stability",
                                          "trusted receipt lifecycle"]}
    return {"schema": 1, "promotion_eligible": False, "classifications": classifications,
            "runtime": runtime_info, "chapters": result}

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    data = report(root, args.html, runtime())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(canonical(data)+b"\n")
