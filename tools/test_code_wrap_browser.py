"""Verify display-only wrapping next to the existing copy control."""
import argparse
import os
import json
from html import escape
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
SOURCE = '    print("' + 'abc' * 80 + '")\n    x = 2'

def fixture(page):
    block = f'<div class="cell_input"><div class="highlight"><pre><span>{SOURCE}</span></pre><button class="copybtn" type="button">Copy</button></div></div>'
    html = f'''<!doctype html><html><head><style>
    * {{box-sizing:border-box}} body {{margin:16px}} .highlight {{position:relative}}
    pre {{white-space:pre;overflow:auto;font:14px monospace;margin:0;padding:8px}}
    .copybtn {{position:absolute;right:4px;top:4px;width:32px;height:32px;padding:0}}
    {(ROOT/'_static/code-wrap.css').read_text()}</style></head><body>{block*2}
    <div class="cell_output"><div class="highlight"><pre>Output stays unchanged</pre></div></div>
    <script>{(ROOT/'_static/code-wrap.js').read_text()}</script>
    <script>document.querySelectorAll('.copybtn').forEach(b=>b.addEventListener('click',()=>window.copied=b.parentElement.querySelector('pre').innerText));</script>
    </body></html>'''
    page.route('https://book.test/**', lambda route: route.fulfill(content_type='text/html', body=html))
    page.goto('https://book.test/one')
    controls = page.get_by_role('button', name='Wrap code lines in all cells')
    expect(controls).to_have_count(2)
    button = controls.first
    pre = page.locator('.cell_input pre').first
    expect(button).to_have_attribute('aria-pressed', 'true')
    assert button.inner_text() == '' and button.locator('svg[aria-hidden=true]').count() == 1
    for theme, on, off in [('light','rgb(0, 86, 214)','rgb(98, 107, 117)'),('dark','rgb(18, 97, 204)','rgb(173, 181, 191)')]:
        page.evaluate('theme=>document.documentElement.dataset.theme=theme', theme)
        assert button.evaluate('b=>getComputedStyle(b).backgroundColor') == on
        assert button.evaluate('b=>getComputedStyle(b).color') == 'rgb(255, 255, 255)'
        button.click()
        assert button.evaluate('b=>getComputedStyle(b).color') == off
        expect(controls.last).to_have_attribute('aria-pressed', 'false')
        button.click()
        for width in (320, 665, 1050):
            page.set_viewport_size({'width': width, 'height': 800})
            assert pre.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
            adjacent(page.locator('.highlight.etamu-code').first)
            assert pre.inner_text() == SOURCE and pre.text_content() == SOURCE
            assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')
    page.locator('.copybtn').first.click()
    assert page.evaluate('window.copied') == SOURCE
    button.press('Space')
    expect(controls.last).to_have_attribute('aria-pressed', 'false')
    page.goto('https://book.test/two')
    expect(button).to_have_attribute('aria-pressed', 'false')
    assert pre.evaluate('e=>e.scrollWidth>e.clientWidth')
    page.locator('.copybtn').first.click()
    assert page.evaluate('window.copied') == SOURCE
    button.press('Enter')
    expect(button).to_have_attribute('aria-pressed', 'true')
    assert pre.inner_text() == SOURCE
    assert page.locator('.cell_output .etamu-wrap-button').count() == 0
    print('PASS: fixture, widths/themes, keyboard, persistence, synchronized state and unchanged clipboard input.')
    # Exact latest IntroPhysics sample. Commas in syntax-highlighted spans are
    # preserved, and only the last two parameters move to a continuation.
    sample = "    ax.scatter([left,right],[speed,speed],facecolors='white',edgecolors='tab:blue',s=s,zorder=4)"
    marked = escape(sample).replace(',', '<span class="p">,</span>')
    example = html.replace(SOURCE, marked)
    page.route('https://book.test/sample', lambda route: route.fulfill(content_type='text/html', body=example))
    page.set_viewport_size({'width':1200,'height':800})
    page.goto('https://book.test/sample')
    page.add_style_tag(content='pre {font:16px monospace; width:94ch; padding-inline:0}')
    other = page.locator('.cell_input pre').nth(1)
    expect(pre.locator('.etamu-break')).to_have_count(1)
    expect(other.locator('.etamu-break')).to_have_count(1)
    assert pre.evaluate("e=>e.innerHTML.split('class=\"etamu-break\"')[0].includes('tab:blue')")
    assert pre.inner_text()==sample and pre.text_content()==sample
    assert pre.evaluate('e=>e.scrollWidth<=e.clientWidth+1')
    page.locator('.copybtn').first.click()
    assert page.evaluate('window.copied')==sample
    button.click()
    assert pre.evaluate('e=>e.scrollWidth>e.clientWidth')
    page.locator('.copybtn').first.click()
    assert page.evaluate('window.copied')==sample
    button.click()
    pre.evaluate("e=>e.style.width='105ch'")
    # Each cell has an independent ResizeObserver. The other 94ch cell
    # must keep its marker after the first cell widens to 105ch.
    expect(pre.locator('.etamu-break')).to_have_count(0)
    expect(other.locator('.etamu-break')).to_have_count(1)
    assert pre.inner_text()==sample and pre.text_content()==sample
    assert other.inner_text()==sample and other.text_content()==sample
    # Reverse the widths and require the marker to follow each cell, not
    # the page. Both transitions are necessary, and no marker is removed
    # simply to satisfy a document-wide assertion.
    pre.evaluate("e=>e.style.width='94ch'")
    expect(pre.locator('.etamu-break')).to_have_count(1)
    other.evaluate("e=>e.style.width='105ch'")
    expect(other.locator('.etamu-break')).to_have_count(0)
    expect(pre.locator('.etamu-break')).to_have_count(1)
    assert pre.inner_text()==other.inner_text()==sample
    assert pre.text_content()==other.text_content()==sample
    print('PASS: argument-aware continuation, source and copy text, independent per-cell resize without stale breaks.')

def adjacent(box):
    wrap = box.locator(':scope > .etamu-wrap-button')
    copy = box.locator(':scope > .copybtn')
    expect(copy).to_have_count(1)
    a, b = wrap.bounding_box(), copy.bounding_box()
    assert a and b and a['x']+a['width'] <= b['x']+1, (a,b)
    assert abs(a['y']-b['y']) <= 2, (a,b)

def rendered(page, base):
    for width in (375, 820, 1200):
        page.set_viewport_size({'width':width,'height':850})
        page.goto(base+'/Chapter_4/structure-of-the-atom.html')
        box = page.locator('.cell_input .highlight.etamu-code').first
        pre = box.locator('pre')
        button = box.locator('.etamu-wrap-button')
        expect(button).to_be_attached()
        before = pre.text_content()
        adjacent(box)
        state = button.get_attribute('aria-pressed')
        button.press('Enter')
        expect(button).to_have_attribute('aria-pressed', 'false' if state=='true' else 'true')
        assert pre.text_content()==before
        page.goto(base+'/Chapter_3/experimental-quantum-physics.html')
        first=page.locator('.cell_input .highlight.etamu-code .etamu-wrap-button').first
        expect(first).to_have_attribute('aria-pressed', 'false' if state=='true' else 'true')
        first.press('Enter')
        assert page.locator('.cell_output .etamu-wrap-button').count()==0
    print('PASS: rendered Chapter 3/4 copy adjacency and cross-page preference at phone/tablet/desktop widths.')

def rendered_chapter(page, base, chapter):
    """Development-only page-local checks; full cross-page gate is unchanged."""
    path = {3: 'Chapter_3/experimental-quantum-physics.html',
            4: 'Chapter_4/structure-of-the-atom.html'}[chapter]
    for width in (375, 820, 1200):
        page.set_viewport_size({'width': width, 'height': 850})
        page.goto(base + '/' + path)
        box = page.locator('.cell_input .highlight.etamu-code').first
        pre = box.locator('pre')
        button = box.locator('.etamu-wrap-button')
        expect(button).to_be_attached()
        before = pre.text_content()
        adjacent(box)
        state = button.get_attribute('aria-pressed')
        button.press('Enter')
        expect(button).to_have_attribute('aria-pressed', 'false' if state == 'true' else 'true')
        assert pre.text_content() == before
        assert page.locator('.cell_output .etamu-wrap-button').count() == 0
    print(f'PASS: rendered Chapter {chapter} copy adjacency and local wrapping.')


def run_with_diagnostics(page, name, test):
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    try:
        test(page)
    except Exception as exc:
        folder = Path(os.environ.get('MP_BROWSER_DIAGNOSTICS', str(ROOT / 'browser-diagnostics'))) / name
        folder.mkdir(parents=True, exist_ok=True)
        info = {'error': str(exc), 'pageErrors': errors, 'url': page.url}
        try:
            info['blocks'] = page.locator('.cell_input pre').evaluate_all(
                """blocks => blocks.map(pre => ({
                  width: pre.clientWidth, scrollWidth: pre.scrollWidth,
                  font: getComputedStyle(pre).font,
                  markers: pre.querySelectorAll('.etamu-break').length,
                  source: pre.textContent
                }))"""
            )
        except Exception as capture_error:
            info['geometryError'] = str(capture_error)
        (folder / 'failure.json').write_text(json.dumps(info, indent=2))
        for path, capture in (
            ('page.html', lambda: (folder / 'page.html').write_text(page.content())),
            ('screenshot.png', lambda: page.screenshot(path=folder / 'screenshot.png', timeout=5000)),
        ):
            try:
                capture()
            except Exception as capture_error:
                print(f'Could not capture {path}: {capture_error}')
        raise

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--chromium')
    parser.add_argument('--html',type=Path)
    parser.add_argument('--chapter', type=int, choices=(3, 4), action='append',
                        help='development only: page-local checks')
    args=parser.parse_args()
    if args.chapter and not args.html:
        parser.error('--chapter requires --html')
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.chromium)
        try:
            page=browser.new_page()
            run_with_diagnostics(page, "code-wrap-fixture", fixture)
            page.close()
            if args.html:
                server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(args.html.resolve())))
                Thread(target=server.serve_forever,daemon=True).start()
                try:
                    base = f'http://127.0.0.1:{server.server_port}'
                    if args.chapter:
                        for chapter in sorted(set(args.chapter)):
                            run_with_diagnostics(browser.new_page(), f'code-wrap-chapter-{chapter}',
                                                 lambda page: rendered_chapter(page, base, chapter))
                    else:
                        run_with_diagnostics(browser.new_page(), 'code-wrap-rendered', lambda page: rendered(page, base))
                finally:
                    server.shutdown();server.server_close()
        finally:
            browser.close()
if __name__=='__main__':
    main()
