"""Browser smoke tests for local activities and, when supplied, rendered book tabs."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import sys
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def layout(page):
    sizes = page.locator('.vf-layout').evaluate("e => ({w:e.clientWidth,d:e.querySelector('.vf-display').getBoundingClientRect().width,c:e.querySelector('.controls').getBoundingClientRect().width})")
    if page.viewport_size['width'] >= 760:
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


def blackbody(page, base):
    page.goto(base + "/_static/blackbody-radiation-v1.3.html?mode=full&tab=sandbox&theme=light")
    expect(page.locator('[data-mode="sandbox"]')).to_have_attribute("aria-current", "page")
    expect(page.locator("#bkReset")).to_be_visible()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    page.get_by_role("group", name="Theme", exact=True).get_by_role("button", name="Dark").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    sizes = page.locator('#view-sandbox > .grid').evaluate("e => ({w:e.clientWidth,d:e.firstElementChild.getBoundingClientRect().width,c:e.querySelector('aside').getBoundingClientRect().width})")
    if page.viewport_size['width'] >= 760:
        assert sizes['d'] >= .75*sizes['w'] and sizes['c'] <= .20*sizes['w']+1, sizes
    else:
        assert sizes['d'] >= .99*sizes['w'], sizes
    page.locator('#bkT').focus()
    before = page.locator('#bkTv').input_value()
    page.keyboard.press('End')
    assert page.locator('#bkTv').input_value() != before
    page.locator("#bkReset").click()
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


def book_tabs(page, base):
    page.goto(base + "/Chapter_3/experimental-quantum-physics.html")
    for stem in ("blackbody-radiation-v1.3.html", "photoelectric-effect.html", "hydrogen-spectral-series.html", "compton-scattering.html"):
        print(f"Checking rendered tab: {stem}", flush=True)
        frame = page.locator(f'iframe[src*="{stem}"]')
        tabset, panel, radio = activate_frame(page, frame)
        expect(frame.content_frame.locator("body")).to_be_visible()
        expect(panel.locator(f'a[href*="{stem}"]')).to_be_visible()
        expect(frame.content_frame.locator("#bkReset" if stem.startswith("blackbody") else "#reset")).to_be_visible()
        first = tabset.locator(":scope > input[type=radio]").first
        first_id = first.get_attribute("id")
        assert first_id and first_id != radio.get_attribute("id")
        tabset.locator(f':scope > label[for={json.dumps(first_id)}]').click()
        expect(first).to_be_checked()
        expect(frame).not_to_be_visible()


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


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, help="Built book root; test actual tab switching too")
    parser.add_argument("--chromium", help="Optional local Chromium executable")
    parser.add_argument("--diagnostics", type=Path, default=ROOT / "browser-diagnostics")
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
