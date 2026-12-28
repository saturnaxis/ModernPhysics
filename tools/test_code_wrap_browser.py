"""Verify display-only wrapping next to the existing copy control."""
import argparse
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
    for theme in ('light','dark'):
        page.evaluate('theme=>document.documentElement.dataset.theme=theme', theme)
        before = button.evaluate('b=>getComputedStyle(b).color')
        button.click()
        assert before != button.evaluate('b=>getComputedStyle(b).color')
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

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--chromium')
    parser.add_argument('--html',type=Path)
    args=parser.parse_args()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=args.chromium)
        try:
            page=browser.new_page()
            fixture(page)
            page.close()
            if args.html:
                server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(args.html.resolve())))
                Thread(target=server.serve_forever,daemon=True).start()
                try:
                    rendered(browser.new_page(),f'http://127.0.0.1:{server.server_port}')
                finally:
                    server.shutdown();server.server_close()
        finally:
            browser.close()
if __name__=='__main__':
    main()
