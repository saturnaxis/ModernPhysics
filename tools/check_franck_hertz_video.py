"""Protect the author-approved video, historical source and native Watch presentation."""
import hashlib
import json
import sys
from pathlib import Path
from test_franck_hertz_video_candidate import Tags
from generate_franck_hertz_video_preview import ROOT, CAND, preview

REG = ROOT / "Design/CHAPTER04_FRANCK_HERTZ_VIDEO_ACCEPTED_BASELINE.json"
CAND_REG = ROOT / "Design/CHAPTER04_FRANCK_HERTZ_VIDEO_CANDIDATE.json"
CHAPTER = ROOT / "Chapter_4/structure-of-the-atom.ipynb"
TITLE = "Watch: Franck–Hertz Experiment (8:18)"
ID = "aFLnOglBxDk"
URL = "https://www.youtube.com/embed/" + ID
MARKER = "Within the context of Bohr's picture"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def fragment(source):
    return ',\n'.join('    ' + json.dumps(line, ensure_ascii=False) for line in source.splitlines(keepends=True))


def prior_notebook_bytes():
    """Remove only the exact approved video addition before earlier reversals."""
    reg = json.loads(REG.read_text())
    raw = CHAPTER.read_text()
    nb = json.loads(raw)
    cell = ''.join(nb["cells"][reg["chapter_cell_index"]]["source"])
    watch = (CAND / "watch.md").read_text()
    assert digest(cell.encode()) == reg["accepted_cell_sha256"], "Accepted video cell changed"
    assert cell.count(watch) == 1 and raw.count(ID) == 2, "Missing or duplicated video"
    assert watch + "\n" + MARKER in cell, "Watch placement changed"
    previous = cell.replace(watch + "\n", "", 1)
    assert digest(previous.encode()) == reg["prior_cell_sha256"]
    assert raw.count(fragment(cell)) == 1
    result = raw.replace(fragment(cell), fragment(previous), 1).encode()
    assert digest(result) == reg["prior_notebook_sha256"], "Franck–Hertz predecessor reconstruction mismatch"
    return result


def player_contract(html):
    reg = json.loads(CAND_REG.read_text())
    parser = Tags()
    parser.feed(html)
    assert len(parser.frames) == 1
    frame = parser.frames[0]
    assert frame["src"] == URL
    assert frame["title"] == "Franck–Hertz Experiment — Quantum Physics Laboratory, University of Valencia"
    assert (frame["width"], frame["height"]) == ("720", "405")
    assert "autoplay" not in frame["allow"] and "autoplay" not in frame["src"]
    assert "allowfullscreen" in frame and frame["loading"] == "lazy"
    assert frame["referrerpolicy"] == "strict-origin-when-cross-origin"
    assert [link["href"] for link in parser.links] == [reg["institution_url"], reg["watch_url"]]
    assert "4.9 V" in html and "4.9 eV" in html


def verify_source():
    reg = json.loads(REG.read_text())
    assert reg["status"] == "author accepted and integrated; hosted verification pending"
    assert len(reg["author_approved_criteria"]) == 5 and reg["video_id"] == ID
    for path, expected in reg["sha256"].items():
        assert digest((ROOT / path).read_bytes()) == expected, path
    candidate = json.loads(CAND_REG.read_text())
    assert reg["prior_notebook_sha256"] == candidate["baseline_chapter_sha256"]
    for path, expected in candidate["sha256"].items():
        assert reg["sha256"][path] == expected, path
    assert '"Design/**"' in (ROOT / "_config.yml").read_text()
    html = (CAND / "Franck-Hertz-video-v1.3.07.06.html").read_text()
    assert html == preview()
    player_contract(html)
    before = prior_notebook_bytes()
    # The approved Watch is optional media, not required reading.
    sys.path.insert(0, str(ROOT / "_ext"))
    from etamu_reading_metadata import classify
    a, b = classify(json.loads(before)), classify(json.loads(CHAPTER.read_text()))
    assert a["diagnostics"] == b["diagnostics"]
    assert all(a["counts"][k] == b["counts"][k] for k in a["counts"] if k not in ("multimedia", "media_blocks"))
    assert b["counts"]["media_blocks"] == a["counts"]["media_blocks"] + 1
    assert b["counts"]["multimedia"] > a["counts"]["multimedia"]
    print(f"Franck–Hertz video: exact candidate, author approval, predecessor, and unchanged required reading passed: {reg['prior_notebook_sha256']}.")


def verify_rendered_text(html):
    assert html.count(URL) == 1 and html.count(TITLE) == 1
    start = html.index('id="fh-voltage-fig"')
    after_figure = html.index('</figure>', start) + len('</figure>')
    end = html.index("Within the context of Bohr", after_figure)
    region = html[after_figure:end]
    assert '<figure' not in region and TITLE in region
    # Restrict the player and credit to the one native tip admonition after F11.
    import re
    match = re.search(r'<div\b[^>]*class="[^"]*\badmonition\b[^"]*"[^>]*>\s*<p\b[^>]*class="admonition-title"[^>]*>[^<]*'+re.escape(TITLE)+r'</p>(.*?)</div>', region, re.S)
    assert match and 'tip' in re.search(r'class="([^"]*)"', match.group(0).split('>', 1)[0]).group(1).split(), "Expected native unnumbered Watch tip after F11"
    player_contract(match.group(0))
    assert '4.9 V spacing between successive current minima' in match.group(0)


def verify_rendered(html_root):
    verify_rendered_text((html_root / "Chapter_4/structure-of-the-atom.html").read_text())
    print("Franck–Hertz video: native unnumbered Watch after F11, original player, prompt, attribution and direct fallback passed.")


def verify_candidate_layout(browser):
    verify_source()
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


def verify_browser(browser, base_url):
    verify_candidate_layout(browser)
    for width in (390, 768, 1280):
        for theme in ("light", "dark"):
            for zoom in (1, 1.2):
                # Reduced CSS viewport is the layout equivalent of browser zoom.
                page = browser.new_page(viewport={"width": round(width/zoom), "height": round(900/zoom)}, color_scheme=theme)
                try:
                    def intercept(route):
                        if route.request.url == URL:
                            route.fulfill(status=200, content_type="text/html", body="<html><body>Layout fixture only</body></html>")
                        elif route.request.url.startswith(base_url + "/"):
                            route.continue_()
                        else:
                            route.abort()
                    page.route("**/*", intercept)
                    page.goto(base_url + "/Chapter_4/structure-of-the-atom.html", wait_until="load")
                    page.evaluate("(theme)=>document.documentElement.dataset.theme=theme", theme)
                    frame = page.locator('iframe[src="'+URL+'"]')
                    assert frame.count() == 1
                    box = page.locator(".admonition.tip").filter(has=frame)
                    assert box.count() == 1
                    frame.scroll_into_view_if_needed()
                    result = frame.evaluate("""e => {
                      const p=e.closest('.admonition'), s=getComputedStyle(p), r=e.getBoundingClientRect(),
                        b=p.getBoundingClientRect(), left=b.left+parseFloat(s.paddingLeft)+parseFloat(s.borderLeftWidth),
                        right=b.right-parseFloat(s.paddingRight)-parseFloat(s.borderRightWidth);
                      return {w:r.width,h:r.height,left:r.left,right:r.right,cl:left,cr:right,
                        figure:!!e.closest('figure')};
                    }""")
                    assert not result["figure"] and result["w"]>0 and abs(result["w"]/result["h"]-16/9)<.03, result
                    assert abs(result["w"]-min(720,result["cr"]-result["cl"]))<3, result
                    assert abs(result["left"]+result["right"]-result["cl"]-result["cr"])<3, result
                    assert result["left"]>=result["cl"]-1 and result["right"]<=result["cr"]+1, result
                    assert frame.get_attribute("title")
                    credit = box.get_by_role("link", name="Quantum Physics Laboratory, University of Valencia")
                    fallback = box.get_by_role("link", name="Watch directly on YouTube")
                    assert credit.is_visible() and fallback.is_visible()
                    credit.focus()
                    page.keyboard.press("Tab")
                    assert fallback.evaluate("(el)=>el===document.activeElement")
                    print(f"Franck–Hertz native Watch: {width}px {theme} {zoom:.0%}: layout and keyboard passed (fixture, not playback).", flush=True)
                finally:
                    page.close()


if __name__ == "__main__":
    verify_source()
