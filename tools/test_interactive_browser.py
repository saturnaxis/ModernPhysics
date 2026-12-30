"""Browser smoke tests for local activities and, when supplied, rendered book tabs."""
import argparse
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import re
import sys
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def layout(page):
    sizes = page.locator('.vf-layout').evaluate("e => ({w:e.clientWidth,d:e.querySelector('.vf-display').getBoundingClientRect().width,c:e.querySelector('.controls').getBoundingClientRect().width})")
    if page.evaluate("matchMedia('(min-width:480px) and (min-device-width:600px)').matches"):
        assert sizes['d'] >= .75*sizes['w'] and sizes['c'] <= .20*sizes['w']+1, sizes
    else:
        assert sizes['d'] >= .99*sizes['w'], sizes
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')


def photo(page, base):
    page.goto(base + "/_static/photoelectric-effect.html")
    expect(page.locator("#stop")).to_have_text("0.66 V")
    layout(page)
    page.get_by_role("button", name="Photocurrent").click()
    expect(page.locator("#currentChart")).to_be_visible()
    if page.evaluate("matchMedia('(min-width:480px) and (min-device-width:600px)').matches"):
        page.wait_for_function("""()=>{const a=document.querySelector('#currentChart').getBoundingClientRect(),b=document.querySelector('.controls').getBoundingClientRect();return Math.abs(a.top+a.height/2-b.top-b.height/2)<3;}""")
    page.get_by_role("button", name="Stopping potential", exact=True).click()
    page.get_by_role("button", name="Sodium").click()
    expect(page.locator("#work")).to_have_text("2.36 eV")
    page.get_by_role("button", name="Zinc").click()
    page.locator("#wave").focus()
    page.keyboard.press("End")
    expect(page.locator("#waveValue")).to_have_text("700 nm")
    expect(page.locator("#stop")).to_have_text("—")
    expect(page.locator("#current")).to_have_text("0.000 µA")
    page.get_by_role("button", name="Reset").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#waveValue")).to_have_text("250 nm")
    expect(page.locator("#stop")).to_have_text("0.66 V")
    page.locator("#irr").focus()
    page.keyboard.press("Home")
    expect(page.locator("#status")).to_contain_text("no incident light")
    expect(page.locator("#stop")).to_have_text("0.66 V")
    page.get_by_role("button", name="Reset").click()
    page.locator("#voltage").focus()
    page.keyboard.press("Home")
    expect(page.locator("#status")).to_contain_text("stops all electrons")
    expect(page.locator("#current")).to_have_text("0.000 µA")
    page.get_by_role("button", name="Reset").click()
    for theme in ("dark", "light"):
        page.get_by_role("group", name="Theme", exact=True).locator(f'button[data-value="{theme}"]').click()
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    assert page.locator("#plotDesc").text_content()


BLACKBODY_ROOT = "#view-sandbox > .grid"
BLACKBODY_URL = "/_static/blackbody-radiation-v1.3.html"
WIDE_MEDIA = "(min-width:480px) and (min-device-width:600px)"

# Select both elements INSIDE the same active layout. A bare document-wide
# aside matched the hidden Walkthrough column in the previous release.
ALIGNMENT = """({root,graph,controls}) => {
    const r=document.querySelector(root), a=r?.querySelector(graph), b=r?.querySelector(controls);
    const box=e=>{if(!e)return null;const x=e.getBoundingClientRect();return {
        top:x.top,bottom:x.bottom,left:x.left,right:x.right,width:x.width,height:x.height,
        centerY:x.top+x.height/2,visible:!!(x.width&&x.height&&e.getClientRects().length),
        owner:e.closest('section')?.id||null};};
    const g=box(a),c=box(b),firstAside=box(document.querySelector('aside'));
    return {root:box(r),graph:g,controls:c,firstAside,
        centerDelta:g&&c?Math.abs(g.centerY-c.centerY):null,
        heading:box(a?.closest('.bkspec')?.querySelector('.charthead')),
        controlOffset:b?.style.getPropertyValue('--sandbox-control-offset')||null};
}"""

def alignment_args(black):
    return {"root": BLACKBODY_ROOT if black else ".vf-layout",
            "graph": "#bkSpecCv" if black else ".vf-display figure:not([hidden]) svg",
            "controls": ":scope > aside" if black else ".controls"}


def assert_alignment(page, black):
    args = alignment_args(black)
    page.wait_for_function("args=>{const m=(" + ALIGNMENT + ")(args);return m.graph?.visible&&m.controls?.visible&&m.centerDelta<3;}", arg=args, timeout=10000)
    m = page.evaluate(ALIGNMENT, args)
    assert m["centerDelta"] < 3, m
    if black:
        assert m["graph"]["owner"] == m["controls"]["owner"] == "view-sandbox", m
        # No oversized row above the graph: the heading is immediately above it.
        assert m["heading"] and -1 <= m["graph"]["top"] - m["heading"]["bottom"] <= 12, m
    return m


def activate_sandbox(page, base, manual=False, theme=None):
    url = base + BLACKBODY_URL + ("?mode=full&tab=menu" if manual else "?mode=full&tab=sandbox")
    if theme:
        url += "&theme=" + theme
    page.goto(url)
    tab = page.locator('[data-mode="sandbox"]')
    if manual:
        expect(tab).not_to_have_attribute("aria-current", "page")
        tab.click()
    expect(tab).to_have_attribute("aria-current", "page")
    expect(page.locator(BLACKBODY_ROOT)).to_be_visible()
    expect(page.locator("#bkSpecCv")).to_be_visible()
    expect(page.locator("#bkReset")).to_be_visible()


def blackbody(page, base):
    activate_sandbox(page, base, theme="light")
    expect(page.locator('[data-mode="sandbox"]')).to_have_attribute("aria-current", "page")
    expect(page.locator("#bkReset")).to_be_visible()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    page.get_by_role("group", name="Theme", exact=True).get_by_role("button", name="Dark").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    sizes = page.locator('#view-sandbox > .grid').evaluate("e => ({w:e.clientWidth,d:e.firstElementChild.getBoundingClientRect().width,c:e.querySelector('aside').getBoundingClientRect().width})")
    if page.evaluate("matchMedia('(min-width:480px) and (min-device-width:600px)').matches"):
        assert sizes['d'] >= .75*sizes['w'] and sizes['c'] <= .20*sizes['w']+1, sizes
    else:
        assert sizes['d'] >= .99*sizes['w'], sizes
    page.locator('#bkT').focus()
    before = page.locator('#bkTv').input_value()
    page.keyboard.press('End')
    assert page.locator('#bkTv').input_value() != before
    page.locator("#bkReset").click()
    if page.evaluate("matchMedia(" + json.dumps(WIDE_MEDIA) + ").matches"):
        assert_alignment(page, True)
        top = page.locator("#bkSpecCv").evaluate("e=>e.getBoundingClientRect().top+scrollY")
        for detail in page.locator("#view-sandbox .advanced-disclosure").all():
            expect(detail).not_to_have_attribute("open", "")
            detail.locator("summary").click()
            expect(detail.locator(".pbody")).to_be_visible()
            assert abs(page.locator("#bkSpecCv").evaluate("e=>e.getBoundingClientRect().top+scrollY") - top) < 3
            assert not page.evaluate(CLIPPED_CONTROLS)
            detail.locator("summary").click()
            expect(detail.locator(".pbody")).not_to_be_visible()
            assert_alignment(page, True)
    page.goto(base + "/_static/blackbody-radiation-v1.3.html?tab=modes")
    expect(page.locator('[data-mode="modes"]')).to_have_attribute("aria-current", "page")


def new_activities(page, base):
    page.goto(base + "/_static/hydrogen-spectral-series.html")
    expect(page.locator("#region")).to_have_text("Visible")
    layout(page)
    page.get_by_role("button", name="Pfund (5)").click()
    expect(page.locator("#upper")).to_have_attribute("min", "6")
    expect(page.locator("#region")).to_have_text("Infrared")
    page.locator("#upper").focus()
    page.keyboard.press("End")
    expect(page.locator("#upperValue")).to_have_text("20")
    page.locator("#reset").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#upperValue")).to_have_text("3")
    for file in ("hydrogen-spectral-series.html", "compton-scattering.html"):
        page.goto(base + "/_static/" + file)
        layout(page)
        for theme in ("dark", "light", "auto"):
            page.get_by_role("group", name="Theme", exact=True).locator(f'button[data-value="{theme}"]').click()
            expect(page.locator("html")).to_have_attribute("data-theme", theme)
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
        assert page.locator("#plotDesc").text_content()
    page.locator("#angle").focus()
    page.keyboard.press("Home")
    expect(page.locator("#direction")).to_have_text("Undefined")
    expect(page.locator("#shift")).to_have_text("0.000000 nm")
    page.keyboard.press("End")
    expect(page.locator("#shift")).to_have_text("0.004853 nm")
    expect(page.locator("#direction")).to_have_text("0.0°")
    page.locator("#reset").focus()
    page.keyboard.press("Enter")
    expect(page.locator("#angleValue")).to_have_text("90°")


def activate_frame(page, frame):
    expect(frame).to_have_count(1)
    panel = frame.locator("xpath=ancestor::div[contains(concat(' ', normalize-space(@class), ' '), ' sd-tab-content ')][1]")
    expect(panel).to_have_count(1)
    tabset = panel.locator("xpath=parent::*[contains(concat(' ', normalize-space(@class), ' '), ' sd-tab-set ')]")
    expect(tabset).to_have_count(1)
    label = panel.locator("xpath=preceding-sibling::*[1][self::label]")
    expect(label).to_have_count(1)
    control_id = label.get_attribute("for")
    assert control_id, "Tab label lacks associated radio ID"
    radio = tabset.locator(f'input[type="radio"][id={json.dumps(control_id)}]')
    expect(radio).to_have_count(1)
    assert label.evaluate("el => el.control === el.previousElementSibling"), "Tab radio and label are not adjacent"
    expect(radio).not_to_be_checked()
    expect(frame).not_to_be_visible()
    label.click()
    expect(radio).to_be_checked()
    expect(panel).to_be_visible()
    expect(frame).to_be_visible()
    return tabset, panel, radio


def tab_fixture(page, base):
    # Match the radio/label/panel structure in the existing rendered book.
    page.set_content('''<style>.sd-tab-content{display:none}input:checked+label+div{display:block}</style>
    <div class="sd-tab-set"><input type="radio" name="a" id="a" checked><label for="a">Original</label>
    <div class="sd-tab-content">Original</div><input type="radio" name="a" id="b">
    <label for="b">\n <span>Interactive activity</span>\n</label><div class="sd-tab-content"><iframe srcdoc="test"></iframe></div></div>''')
    activate_frame(page, page.locator("iframe"))

    # Regression fixture: the hidden preceding aside must not satisfy or
    # invalidate the visible Sandbox alignment predicate.
    page.set_content("""<section id="view-walk" style="display:none"><aside></aside></section>
      <section id="view-sandbox"><div class="grid" style="display:flex;align-items:center">
      <div class="col"><div class="bkspec"><div class="charthead" style="height:20px">Spectrum</div>
      <canvas id="bkSpecCv" width="200" height="100" style="display:block"></canvas></div></div>
      <aside style="width:100px;height:100px;margin-top:20px"></aside></div></section>""")
    m = page.evaluate(ALIGNMENT, alignment_args(True))
    assert m["firstAside"]["owner"] == "view-walk" and not m["firstAside"]["visible"], m
    assert m["controls"]["owner"] == "view-sandbox" and m["controls"]["visible"], m
    assert_alignment(page, True)


def book_tabs(page, base):
    page.goto(base + "/Chapter_3/experimental-quantum-physics.html")
    figure = page.locator("figure#compton-scattering-fig")
    expect(figure).to_have_count(1)
    caption = figure.locator(":scope > figcaption")
    expect(caption).to_contain_text("synthetic measurement points")
    expect(caption).to_contain_text("Fig. 3.18")
    for label, asset in (("Apparatus", "compton_apparatus_panel"), ("Data", "compton_data_panel")):
        figure.locator("label").filter(has_text=re.compile(r"^\s*"+label+r"\s*$")).click()
        image = figure.locator(f'img[src*="{asset}"]')
        expect(image).to_be_visible()
        image.evaluate("e=>e.decode()")
        fit = image.evaluate("""e=>{const r=e.getBoundingClientRect(),p=e.closest('.sd-tab-content'),s=getComputedStyle(p);
            const available=p.clientWidth-parseFloat(s.paddingLeft)-parseFloat(s.paddingRight);
            return {width:r.width,height:r.height,naturalWidth:e.naturalWidth,naturalHeight:e.naturalHeight,
                available,maxHeight:innerHeight*.6,left:r.left,right:r.right,panelLeft:p.getBoundingClientRect().left+p.clientLeft+parseFloat(s.paddingLeft),
                panelRight:p.getBoundingClientRect().right-p.clientLeft-parseFloat(s.paddingRight)};}""")
        assert fit['naturalWidth']>0 and fit['naturalHeight']>0, fit
        expected_width=fit['height']*fit['naturalWidth']/fit['naturalHeight']
        assert abs(fit['width']-expected_width)<=2, f"{label} aspect ratio: {fit}"
        assert fit['width']<=fit['available']+2 and fit['height']<=fit['maxHeight']+2, f"{label} containment: {fit}"
        assert abs((fit['left']+fit['right'])-(fit['panelLeft']+fit['panelRight']))<=4, f"{label} centering: {fit}"
        expect(caption).to_be_visible()
    for stem in ("blackbody-radiation-v1.3.html", "photoelectric-effect.html", "hydrogen-spectral-series.html", "compton-scattering.html"):
        print(f"Checking rendered tab: {stem}", flush=True)
        frame = page.locator(f'iframe[src*="{stem}"]')
        tabset, panel, radio = activate_frame(page, frame)
        expect(frame.content_frame.locator("body")).to_be_visible()
        expect(panel.locator(f'a[href*="{stem}"]')).to_be_visible()
        expect(frame.content_frame.locator("#bkReset" if stem.startswith("blackbody") else "#reset")).to_be_visible()
        # Wait for the same-origin content-height observer after tab activation.
        expect(frame).to_be_visible()
        page.wait_for_function("""stem=>{const f=[...document.querySelectorAll('iframe')].find(x=>x.src.includes(stem));if(!f?.contentDocument)return false;const d=f.contentDocument.documentElement;return d.scrollHeight<=f.clientHeight+3 && d.scrollWidth<=f.clientWidth+2;}""", arg=stem, timeout=15000)
        if stem.startswith("blackbody"):
            doc = frame.content_frame.locator("body")
            if doc.evaluate("e=>matchMedia(" + json.dumps(WIDE_MEDIA) + ").matches"):
                expect(frame.content_frame.locator("#bkSpecCv")).to_be_visible()
                # The iframe has its own active layout; use its frame context.
                f = frame.element_handle().content_frame()
                assert_alignment(f, True)
            clipped = frame.content_frame.locator("body").evaluate("e=> (" + CLIPPED_CONTROLS + ")()")
            assert not clipped, clipped
        first = tabset.locator(":scope > input[type=radio]").first
        first_id = first.get_attribute("id")
        assert first_id and first_id != radio.get_attribute("id")
        tabset.locator(f':scope > label[for={json.dumps(first_id)}]').click()
        expect(first).to_be_checked()
        expect(frame).not_to_be_visible()


GEOMETRY = """() => {const d=document.documentElement;return {width:innerWidth,height:innerHeight,scrollWidth:d.scrollWidth,scrollHeight:d.scrollHeight,bodyWidth:document.body.scrollWidth,overflowing:[...document.querySelectorAll('body *')].filter(e=>{const r=e.getBoundingClientRect();return r.width>0 && (r.right>innerWidth+2 || r.left< -2) && !e.closest('[hidden],.hidden')}).slice(0,80).map(e=>({tag:e.tagName,id:e.id,cls:String(e.className),left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right,scrollWidth:e.scrollWidth,clientWidth:e.clientWidth}))}}"""

# Detect visible controls outside the viewport even when an ancestor clips overflow.
CLIPPED_CONTROLS = """() => [...document.querySelectorAll('button,input:not([type=hidden]),select,textarea,summary')].filter(e=>{const r=e.getBoundingClientRect(),s=getComputedStyle(e);if(!r.width||!r.height||s.visibility==='hidden'||e.closest('[hidden],.hidden'))return false;let l=0,h=innerWidth;for(let p=e.parentElement;p;p=p.parentElement){if(['hidden','clip','auto','scroll'].includes(getComputedStyle(p).overflowX)){const b=p.getBoundingClientRect();l=Math.max(l,b.left+p.clientLeft);h=Math.min(h,b.left+p.clientLeft+p.clientWidth);}}return r.left<l-2||r.right>h+2;}).map(e=>({id:e.id,text:e.textContent.trim().slice(0,80),left:e.getBoundingClientRect().left,right:e.getBoundingClientRect().right}))"""

def geometry(page):
    return {"alignment":page.evaluate(ALIGNMENT, alignment_args(True)), "document":page.evaluate(GEOMETRY),"frames":[{"url":f.url,"geometry":f.evaluate(GEOMETRY),"alignment":f.evaluate(ALIGNMENT,alignment_args(True))} for f in page.frames[1:] if f.url.startswith("http://127.0.0.1")],"iframes":page.locator('iframe').evaluate_all("els=>els.map(e=>({src:e.src,width:e.clientWidth,height:e.clientHeight}))")}


def run_case(browser, width, height, name, test, base, diagnostics):
    context = browser.new_context(viewport={"width": width, "height": height})
    context.tracing.start(screenshots=True, snapshots=True, sources=True)
    page = context.new_page()
    errors = []
    page.on("pageerror", lambda error: errors.append(str(error)))
    folder = diagnostics / f"{name}-{width}x{height}"
    try:
        test(page, base)
        assert not errors, errors
    except Exception:
        folder.mkdir(parents=True, exist_ok=True)
        for filename, capture in (
            ("geometry.json", lambda: (folder / "geometry.json").write_text(json.dumps(geometry(page), indent=2), encoding="utf-8")),
            ("page.html", lambda: (folder / "page.html").write_text(page.content(), encoding="utf-8")),
            ("tabs.html", lambda: (folder / "tabs.html").write_text("\n".join(page.locator(".sd-tab-set").evaluate_all("els => els.map(el => el.outerHTML)")), encoding="utf-8")),
            ("screenshot.png", lambda: page.screenshot(path=folder / "screenshot.png", timeout=10000)),
            ("trace.zip", lambda: context.tracing.stop(path=folder / "trace.zip")),
            ("errors.json", lambda: (folder / "errors.json").write_text(json.dumps(errors), encoding="utf-8")),
        ):
            try:
                capture()
            except Exception as exc:
                print(f"Diagnostic {filename} failed: {exc}", file=sys.stderr)
        raise
    else:
        context.tracing.stop()
    finally:
        context.close()



def zoom_layouts(browser, base, diagnostics):
    failures = []
    count = manual_count = 0
    stems = ("hydrogen-spectral-series.html", "photoelectric-effect.html",
             "compton-scattering.html", "blackbody-radiation-v1.3.html")
    for device, width, height in (("desktop",1100,820),("tablet",820,1000),("phone",375,812)):
        for zoom in (80,90,100,110,120,125,150,200):
            for stem, manual in [(x, False) for x in stems] + [(stems[-1], True)]:
                manual_count += int(manual)
                count += int(not manual)
                name = f"zoom-{device}-{zoom}-{stem.split('.')[0]}" + ("-manual" if manual else "")
                context = browser.new_context(viewport={"width":round(width*100/zoom),"height":round(height*100/zoom)}, screen={"width":width,"height":height}, has_touch=device!="desktop")
                context.tracing.start(screenshots=True, snapshots=True, sources=True)
                page=context.new_page()
                errors=[]
                page.on("pageerror", lambda error: errors.append(str(error)))
                sizes={}
                black=stem.startswith("blackbody")
                args=alignment_args(black)
                try:
                    if black:
                        activate_sandbox(page, base, manual=manual)
                    else:
                        page.goto(base+"/_static/"+stem)
                    selector=args["root"]
                    display=":scope > .col:not(aside)" if black else ".vf-display"
                    controls=args["controls"]
                    expect(page.locator(selector)).to_be_visible()
                    if device!="phone" and zoom<=120:
                        assert_alignment(page, black)
                    # Read current geometry AFTER alignment, not before it settles.
                    sizes=page.locator(selector).evaluate("""(e,s)=>{const d=e.querySelector(s[0]).getBoundingClientRect(),c=e.querySelector(s[1]).getBoundingClientRect();return {w:e.clientWidth,d:d.width,c:c.width,dx:d.x,cx:c.x,dy:d.y,cy:c.y,overflow:e.scrollWidth>e.clientWidth+2}}""",[display,controls])
                    if device!="phone" and zoom<=120:
                        assert sizes['d']>=.75*sizes['w'] and sizes['c']<=.20*sizes['w']+1 and sizes['cx']>sizes['dx'],sizes
                    if device=="phone":
                        assert sizes['d']>=.99*sizes['w'] and sizes['cy']<sizes['dy'],sizes
                    assert not sizes['overflow'] and page.evaluate('document.documentElement.scrollWidth <= innerWidth + 2'),sizes
                    clipped=page.evaluate(CLIPPED_CONTROLS)
                    assert not clipped, clipped
                    assert not errors,errors
                    print(f"PASS {name}",flush=True)
                except Exception as exc:
                    failures.append(f"{name}: {exc}")
                    folder=diagnostics/name
                    folder.mkdir(parents=True,exist_ok=True)
                    (folder/"failure.json").write_text(json.dumps({"error":str(exc),"layout":sizes,"pageErrors":errors,"activation":"manual" if manual else "direct"},indent=2))
                    for filename,capture in (
                        ("alignment.json",lambda: (folder/"alignment.json").write_text(json.dumps(page.evaluate(ALIGNMENT,args),indent=2))),
                        ("geometry.json",lambda: (folder/"geometry.json").write_text(json.dumps(geometry(page),indent=2))),
                        ("screenshot.png",lambda:page.screenshot(path=folder/"screenshot.png",timeout=5000)),
                        ("page.html",lambda:(folder/"page.html").write_text(page.content())),
                        ("trace.zip",lambda:context.tracing.stop(path=folder/"trace.zip"))):
                        try: capture()
                        except Exception as diagnostic_error: print(f"{name} {filename}: {diagnostic_error}",file=sys.stderr)
                else:
                    context.tracing.stop()
                finally:
                    context.close()
    print(f"Zoom cases attempted: {count}; supplemental manual Sandbox cases: {manual_count}; failures: {len(failures)}",flush=True)
    assert count==96 and manual_count==24
    return failures


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, help="Built book root; test actual tab switching too")
    parser.add_argument("--chromium", help="Optional local Chromium executable")
    parser.add_argument("--diagnostics", type=Path, default=Path(os.environ.get("MP_BROWSER_DIAGNOSTICS", str(ROOT / "browser-diagnostics"))))
    args = parser.parse_args()
    root = args.html.resolve() if args.html else ROOT
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=args.chromium)
            try:
                failures = []
                for width, height in ((1100, 820), (820, 1000), (375, 812)):
                    cases = [("tab-fixture", tab_fixture), ("new-activities", new_activities), ("photoelectric", photo), ("blackbody", blackbody)]
                    if args.html:
                        cases.append(("rendered-tabs", book_tabs))
                    for name, test in cases:
                        try:
                            run_case(browser, width, height, name, test, base, args.diagnostics)
                        except Exception as exc:
                            failures.append(f"{name} {width}x{height}: {exc}")
                try:
                    failures.extend(zoom_layouts(browser, base, args.diagnostics))
                except Exception as exc:
                    failures.append(f"zoom layout: {exc}")
                if failures:
                    raise AssertionError("\n".join(failures))
            finally:
                browser.close()
        print("PASS: browser activity, mobile, theme, keyboard and tab smoke tests.")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
