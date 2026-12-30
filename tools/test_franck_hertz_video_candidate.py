"""Candidate-only source and network-isolated layout checks, never live media acceptance."""
import argparse
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from generate_franck_hertz_video_preview import ROOT, CAND, preview

REG = ROOT / "Design/CHAPTER04_FRANCK_HERTZ_VIDEO_CANDIDATE.json"


class Tags(HTMLParser):
    def __init__(self):
        super().__init__()
        self.frames, self.links = [], []

    def handle_starttag(self, tag, attrs):
        if tag == "iframe":
            self.frames.append(dict(attrs))
        if tag == "a":
            self.links.append(dict(attrs))


def test_source():
    reg = json.loads(REG.read_text())
    for path, value in reg["sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == value, path
    assert reg["status"] == "candidate_pending_author_acceptance"
    assert reg["verification"]["live_playback"] == "unverified"
    assert reg["verification"]["caption_accuracy"] == "unverified"
    assert reg["verification"]["embedded_playback"] == "unverified"
    chapter = (ROOT / "Chapter_4/structure-of-the-atom.ipynb").read_bytes()
    # Pending candidate must never appear in an active chapter. An authorized
    # integration requires a new active registry and explicit gate adaptation.
    assert reg["video_id"].encode() not in chapter
    if (ROOT / "VERSION").read_text().strip() == reg["candidate_version"]:
        assert hashlib.sha256(chapter).hexdigest() == reg["baseline_chapter_sha256"]
    assert '"Design/**"' in (ROOT / "_config.yml").read_text()
    html = (CAND / "Franck-Hertz-video-v1.3.07.06.html").read_text()
    assert html == preview()
    parser = Tags()
    parser.feed(html)
    assert len(parser.frames) == 1
    frame = parser.frames[0]
    assert frame["src"] == "https://www.youtube.com/embed/" + reg["video_id"]
    assert frame["title"] == "Franck–Hertz Experiment — Quantum Physics Laboratory, University of Valencia"
    assert (frame["width"], frame["height"]) == ("720", "405")
    assert "autoplay" not in frame["allow"] and "autoplay" not in frame["src"]
    assert "allowfullscreen" in frame and frame["loading"] == "lazy"
    assert frame["referrerpolicy"] == "strict-origin-when-cross-origin"
    assert [x["href"] for x in parser.links] == [reg["institution_url"], reg["watch_url"]]
    assert "4.9 V" in html and "4.9 eV" in html
    print("Franck–Hertz video candidate: exact fingerprints, unchanged chapter, exclusion, preview parity, player and fallback passed.")


def test_browser(browser):
    test_source()
    for width in (390, 768, 1280):
        for theme in ("light", "dark"):
            for zoom in (1, 1.2):
                page = browser.new_page(viewport={"width": width, "height": 900}, color_scheme=theme)
                try:
                    # Only outer page behavior: no third-party network in CI.
                    page.route("**/*", lambda route: route.fulfill(status=200, content_type="text/html", body="<html><body>Layout fixture only</body></html>") if route.request.url.startswith("https://www.youtube.com/embed/") else route.abort())
                    page.set_content(preview(), wait_until="domcontentloaded")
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
                    credit=page.get_by_role("link", name="Quantum Physics Laboratory, University of Valencia")
                    fallback=page.get_by_role("link", name="Watch directly on YouTube")
                    assert credit.is_visible() and fallback.is_visible()
                    credit.focus()
                    page.keyboard.press("Tab")
                    assert fallback.evaluate("(el)=>el===document.activeElement")
                    assert page.locator("iframe").get_attribute("title")
                    print(f"Franck–Hertz video candidate: {width}px {theme} {zoom:.0%}: layout and keyboard passed (fixture, not playback).", flush=True)
                finally:
                    page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--browser", action="store_true")
    parser.add_argument("--chromium")
    args = parser.parse_args()
    if args.browser:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=args.chromium)
            try:
                test_browser(browser)
            finally:
                browser.close()
    else:
        test_source()
