"""Conservative inventory for shadow certification; never authorizes skipping."""
import json
import re
import subprocess
from pathlib import Path
from chapter_certification import dependency_closure

CHAPTERS = tuple(f"Chapter_{n}" for n in range(1, 13))
# Exact command identities, including arguments. Mixed/global suites remain global.
SUITES = [
    [
        "tools/test_interactive_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_code_wrap_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_contents_layout.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_rutherford_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_rutherford_detector_interactive_browser.py"
    ],
    [
        "tools/test_rutherford_detector_toggle_browser.py"
    ],
    [
        "tools/test_f05_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f06_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f07_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f08_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f09_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_moseley_interactive_browser.py"
    ],
    [
        "tools/test_moseley_interactive_math_browser.py"
    ],
    [
        "tools/test_f10_f11_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_thomson_video_candidate.py",
        "--browser"
    ],
    [
        "tools/test_thomson_video_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_rutherford_viewport_browser.py"
    ],
    [
        "tools/test_rutherford_viewport_browser.py",
        "--typography"
    ],
    [
        "tools/test_rutherford_viewport_browser.py",
        "--lineweight"
    ],
    [
        "tools/test_reading_browser.py",
        "--html",
        "_build/html"
    ]
]
OWNERS = ["Chapter_3","*","*","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","Chapter_4","*"]

def inventory(paths, suites, references):
    if suites != SUITES or len(OWNERS) != len(suites):
        raise ValueError("Unknown or incomplete browser suite inventory")
    if len(paths) != len(set(paths)):
        raise ValueError("Ambiguous duplicate path")
    owned = {chapter: [] for chapter in CHAPTERS}
    shared = []
    for path in sorted(paths):
        if not path or Path(path).is_absolute() or ".." in Path(path).parts:
            raise ValueError("Invalid dependency path")
        first = path.split("/")[0]
        if first in owned:
            owned[first].append(path)
        elif first.startswith("Chapter_"):
            raise ValueError("Unknown chapter: " + first)
        else:
            # All non-chapter files are shared until explicitly audited.
            shared.append(path)
    if any(not any(p.endswith(".ipynb") for p in files) for files in owned.values()):
        raise ValueError("Incomplete chapter inventory")
    if set(references) != set(CHAPTERS):
        raise ValueError("Incomplete reference inventory")
    graph = {"shared": []}
    for chapter, targets in references.items():
        if not set(targets) <= set(CHAPTERS):
            raise ValueError("Unknown cross-chapter reference")
        graph[chapter] = sorted(set(targets) | {"shared"})
    result = {}
    for chapter in CHAPTERS:
        closure = dependency_closure(graph, chapter)
        result[chapter] = {
            "dependencies": sorted(shared + [p for c in closure if c != "shared" for p in owned[c]]),
            "chapters": [c for c in closure if c != "shared"],
            "browser": [s for s, owner in zip(suites, OWNERS) if owner == "*" or owner in closure],
        }
    return result

def collect(root):
    root = Path(root)
    paths = subprocess.check_output(["git", "ls-files", "-z"], cwd=root).decode().split("\0")
    paths = [p for p in paths if p]
    refs = {c: set() for c in CHAPTERS}
    for path in paths:
        chapter = path.split("/")[0]
        if chapter in refs and path.endswith((".ipynb", ".md", ".rst", ".html", ".js")):
            data = (root / path).read_text(encoding="utf-8")
            refs[chapter].update(re.findall(r"\bChapter_[0-9]+\b", data))
    # Text references are a lower bound; unknown dynamic references remain
    # uncertified. No result from this collector can authorize omission.
    return inventory(paths, json.loads((root/"tools/browser_suites.json").read_text()), refs)

if __name__ == "__main__":
    print(json.dumps(collect(Path(__file__).resolve().parents[1]), indent=2))
