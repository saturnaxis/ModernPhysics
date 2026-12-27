"""Browser smoke tests for local activities and, when supplied, rendered book tabs."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import re
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]


def photo(page, base):
    page.goto(base + "/_static/photoelectric-effect.html")
    expect(page.locator("#stop")).to_have_text("0.66 V")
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
        page.locator("#theme").select_option(theme)
        expect(page.locator("html")).to_have_attribute("data-theme", theme)
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth + 1")
    assert page.locator("#plotDesc").text_content()


def blackbody(page, base):
    page.goto(base + "/_static/blackbody-radiation-v1.3.html?mode=full&tab=sandbox&theme=light")
    expect(page.locator('[data-mode="sandbox"]')).to_have_attribute("aria-current", "page")
    expect(page.locator("#bkReset")).to_be_visible()
    expect(page.locator("html")).to_have_attribute("data-theme", "light")
    page.locator("#themeBtn").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    page.locator("#bkReset").click()
    page.goto(base + "/_static/blackbody-radiation-v1.3.html?tab=modes")
    expect(page.locator('[data-mode="modes"]')).to_have_attribute("aria-current", "page")


def book_tabs(page, base):
    page.goto(base + "/Chapter_3/experimental-quantum-physics.html")
    for stem in ("blackbody-radiation-v1.3.html", "photoelectric-effect.html"):
        frame = page.locator(f'iframe[src*="{stem}"]')
        expect(frame).to_have_count(1)
        tabset = page.locator(".sd-tab-set").filter(has=frame)
        expect(tabset).to_have_count(1)
        expect(frame).not_to_be_visible()
        tabset.locator("label").filter(has_text=re.compile(r"^Interactive$")).click()
        expect(frame).to_be_visible()
        expect(frame.content_frame.locator("body")).to_be_visible()
        expect(tabset.locator(f'a[href*="{stem}"]')).to_be_visible()
        # Verify the real linked model loaded, not an HTTP 404 document.
        expect(frame.content_frame.locator("#reset" if stem.startswith("photo") else "#bkReset")).to_be_visible()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--html", type=Path, help="Built book root; test actual tab switching too")
    args = parser.parse_args()
    root = args.html.resolve() if args.html else ROOT
    handler = partial(SimpleHTTPRequestHandler, directory=str(root))
    server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
    Thread(target=server.serve_forever, daemon=True).start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        with sync_playwright() as p:
            browser = p.chromium.launch()
            try:
                for width, height in ((850, 820), (375, 812)):
                    page = browser.new_page(viewport={"width": width, "height": height})
                    errors = []
                    page.on("pageerror", lambda error: errors.append(str(error)))
                    photo(page, base)
                    assert not errors, errors
                    # Existing vendor simulation is not redesigned in this release;
                    # its controls, focused view and theme are smoke-tested.
                    blackbody(page, base)
                    assert not errors, errors
                    page.close()
                if args.html:
                    page = browser.new_page(viewport={"width": 1100, "height": 820})
                    book_tabs(page, base)
                    page.close()
            finally:
                browser.close()
        print("PASS: browser activity, mobile, theme, keyboard and tab smoke tests.")
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    main()
