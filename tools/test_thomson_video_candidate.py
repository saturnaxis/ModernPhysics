"""Verify candidate identity, accepted published cell, and standalone layout.
Online player playback and caption quality are deliberately not simulated.
"""
import argparse
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from generate_thomson_video_preview import ROOT, CAND, preview

REG = ROOT / "Design/CHAPTER04_THOMSON_VIDEO_CANDIDATE.json"
class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.frames, self.links = [], []
    def handle_starttag(self, tag, attrs):
        if tag == "iframe": self.frames.append(dict(attrs))
        if tag == "a": self.links.append(dict(attrs))

def test_source():
    reg = json.loads(REG.read_text())
    for path, value in reg["sha256"].items():
        # Preserve the candidate-era gate byte-for-byte in its archive.
        protected = CAND/"original-test_thomson_video_candidate.py" if path == "tools/test_thomson_video_candidate.py" else ROOT/path
        assert hashlib.sha256(protected.read_bytes()).hexdigest() == value, path
    nb = json.loads((ROOT/"Chapter_4/structure-of-the-atom.ipynb").read_text())
    cell = "".join(nb["cells"][0]["source"])
    original = (CAND/"original-cell0.md").read_text()
    assert hashlib.sha256(original.encode()).hexdigest() == reg["original_cell_sha256"]
    start = original.index('<div align="center">')
    end = original.index('</div>', start) + len('</div>') + 1
    snippet = (CAND/"watch.md").read_text()
    assert cell == original[:start] + snippet + original[end:]
    assert cell.count("https://www.youtube.com/embed/JUJPyQtoB5E") == 1
    assert cell.count(snippet) == 1
    html = (CAND/"Thomson-video-v1.3.07.01.html").read_text()
    assert html == preview()
    parser = Tags(); parser.feed(html)
    assert len(parser.frames) == 1
    frame = parser.frames[0]
    assert frame["src"] == "https://www.youtube.com/embed/JUJPyQtoB5E"
    assert frame["title"] == "Thomson's Plum Pudding Model of the Atom — Veritasium"
    assert (frame["width"], frame["height"]) == ("720", "405")
    assert "autoplay" not in frame["allow"] and "allowfullscreen" in frame
    assert frame["referrerpolicy"] == "strict-origin-when-cross-origin"
    assert frame["loading"] == "lazy"
    assert [x["href"] for x in parser.links] == ["https://www.youtube.com/@veritasium", "https://www.youtube.com/watch?v=JUJPyQtoB5E"]
    print("Candidate fingerprints, original cell archive and exact integration, title, fallback, credit, no autoplay, preview parity passed.")

def test_browser():
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for width in (390, 768, 1280):
            for theme in ("light", "dark"):
                for zoom in (1, 1.2):
                    page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme=theme)
                    # Isolate layout from network / third-party player availability.
                    page.route("https://www.youtube.com/**", lambda route: route.fulfill(status=200, content_type="text/html", body="<html><body>Layout fixture only</body></html>"))
                    page.set_content(preview())
                    page.evaluate("(zoom) => document.documentElement.style.zoom = zoom", zoom)
                    result = page.evaluate("""() => {
                      const f=document.querySelector('iframe'), a=f.parentElement,
                        r=f.getBoundingClientRect(), b=a.getBoundingClientRect(), s=getComputedStyle(a);
                      const scale=parseFloat(getComputedStyle(document.documentElement).zoom)||1;
                      const left=b.left+(parseFloat(s.paddingLeft)+parseFloat(s.borderLeftWidth))*scale;
                      const right=b.right-(parseFloat(s.paddingRight)+parseFloat(s.borderRightWidth))*scale;
                      return {w:r.width,h:r.height,left:r.left,right:r.right,cl:left,cr:right,
                        scroll:document.documentElement.scrollWidth, viewport:document.documentElement.clientWidth};
                    }""")
                    assert abs(result["w"]/result["h"]-16/9)<.02, (width,theme,zoom,result)
                    assert abs(result["w"]-min(720*zoom,result["cr"]-result["cl"]))<2, result
                    assert abs((result["left"]+result["right"])-(result["cl"]+result["cr"]))<2, result
                    assert result["left"]>=result["cl"]-1 and result["right"]<=result["cr"]+1, result
                    assert result["scroll"]<=result["viewport"]+1, result
                    # Native keyboard focus, outside the remote player.
                    link=page.get_by_role("link", name="Derek Muller (Veritasium)")
                    link.focus(); page.keyboard.press("Tab")
                    assert page.get_by_role("link", name="Watch directly on YouTube").evaluate("(el)=>el===document.activeElement")
                    assert page.locator("iframe").get_attribute("title")
                    page.close()
        browser.close()
    print("12 standalone layout/keyboard cases passed (network fixture; not playback).")

if __name__ == "__main__":
    arg=argparse.ArgumentParser(); arg.add_argument("--browser",action="store_true")
    args=arg.parse_args()
    test_source()
    if args.browser: test_browser()
