"""Additive exact reversal for the author-approved optional historical Watch."""
import hashlib
import json
import tempfile
from contextlib import contextmanager
from pathlib import Path
import check_classical_collapse as collapse
import check_franck_hertz_video as lab

ROOT = Path(__file__).resolve().parents[1]
CHAPTER = ROOT / "Chapter_4/structure-of-the-atom.ipynb"
REG = ROOT / "Design/CHAPTER04_HISTORICAL_HERTZ_ACCEPTED_BASELINE.json"

def digest(data):
    return hashlib.sha256(data).hexdigest()

def reconstruct():
    reg = json.loads(REG.read_text())
    raw = CHAPTER.read_bytes()
    fragment = reg["fragment"].encode()
    assert reg["author_approved_criteria"] == 5
    assert digest(fragment) == reg["fragment_sha256"]
    assert raw.count(fragment) == 1
    current = json.loads(raw)
    assert current["cells"][reg["cell_index"]] == reg["cell"]
    assert digest("".join(current["cells"][23]["source"]).encode()) == reg["accepted_lab_cell_sha256"]
    before = raw.replace(fragment, b"", 1)
    assert digest(before) == reg["predecessor_sha256"]
    current["cells"].pop(reg["cell_index"])
    assert current == json.loads(before)
    return before

@contextmanager
def predecessor():
    before = reconstruct()
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / CHAPTER.name
        path.write_bytes(before)
        old_lab, old_collapse = lab.CHAPTER, collapse.CHAPTER
        try:
            lab.CHAPTER = collapse.CHAPTER = path
            yield
        finally:
            lab.CHAPTER, collapse.CHAPTER = old_lab, old_collapse

def verify_source():
    import sys
    sys.path.insert(0, str(ROOT / "_ext"))
    from etamu_reading_metadata import classify
    a = classify(json.loads(reconstruct()))
    b = classify(json.loads(CHAPTER.read_bytes()))
    assert a["diagnostics"] == b["diagnostics"]
    assert all(a["counts"][k] == b["counts"][k] for k in a["counts"] if k not in ("multimedia", "media_blocks"))
    assert b["counts"]["media_blocks"] == a["counts"]["media_blocks"] + 1
    assert b["counts"]["multimedia"] > a["counts"]["multimedia"]
    with predecessor():
        collapse.verify_source()
        lab.verify_source()
    print("Historical Hertz: exact predecessor, protected checks and unchanged required reading passed.")

def verify_rendered(html_root):
    collapse.verify_rendered(html_root)
    lab.verify_rendered(html_root)
    from bs4 import BeautifulSoup
    soup = BeautifulSoup((html_root / "Chapter_4/structure-of-the-atom.html").read_text(), "html.parser")
    boxes = [box for box in soup.select(".admonition.tip") if box.select_one(".admonition-title") and box.select_one(".admonition-title").get_text(strip=True) == "Watch: Optional historical resource"]
    assert len(boxes) == 1
    box = boxes[0]
    assert not box.select("iframe, video, figure")
    assert box.find("a", href="https://ilg.physics.ucsb.edu/Courses/RemoteLabs/index.html?linkfile=FH_Remote")
    assert "Gustav Hertz on the Franck–Hertz experiment" in box.get_text()
    assert "discrete electron energy losses" in box.get_text()
    print("Historical Hertz: native optional link-only Watch passed.")

def verify_browser(browser, base_url):
    with predecessor():
        lab.verify_browser(browser, base_url)
