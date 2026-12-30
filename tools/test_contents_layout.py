"""Compare rendered desktop layout with/without the isolated stylesheet; mobile unchanged."""
import argparse
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread

from playwright.sync_api import sync_playwright


def measure(page):
    return page.evaluate('''() => {
      const box = s => {const e=document.querySelector(s), r=e.getBoundingClientRect(), c=getComputedStyle(e);return {width:r.width,left:r.left,right:r.right,visibility:c.visibility,font:c.fontSize,line:c.lineHeight,padding:c.paddingLeft};};
      return {primary:box('.bd-sidebar-primary'), secondary:box('.bd-sidebar-secondary'), article:box('.bd-article-container'), link:box('.bd-toc-nav .nav-link'), root:parseFloat(getComputedStyle(document.documentElement).fontSize)};
    }''')


def main():
    parser=argparse.ArgumentParser(); parser.add_argument('--html',type=Path,required=True); parser.add_argument('--chromium'); args=parser.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(args.html.resolve())))
    Thread(target=server.serve_forever,daemon=True).start()
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(executable_path=args.chromium)
            for width in (390, 960, 1199, 1200, 1440, 1920):
                for theme in ('light','dark'):
                    page=browser.new_page(viewport={'width':width,'height':900})
                    page.route('**/*',lambda route: route.continue_() if route.request.url.startswith('http://127.0.0.1:') else route.abort())
                    page.goto(f'http://127.0.0.1:{server.server_port}/Chapter_3/experimental-quantum-physics.html',wait_until='load')
                    page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
                    sheet=page.locator('link[rel=stylesheet][href*="etamu-contents-layout.css"]')
                    assert sheet.count()==1, 'stylesheet must be registered exactly once'
                    sheet.evaluate('e=>e.disabled=true'); before=measure(page)
                    sheet.evaluate('e=>e.disabled=false'); after=measure(page)
                    assert abs(before['primary']['width']-after['primary']['width'])<1, (width, before, after)
                    if width>=1200:
                        assert abs(after['secondary']['width']-240)<1, after
                        assert abs(float(after['link']['font'][:-2])-.85*after['root'])<.1, after
                        assert abs(float(after['link']['line'][:-2])-1.35*.85*after['root'])<.1, after
                        assert after['secondary']['padding']=='12px', after
                        assert after['article']['width']>before['article']['width']+1, (before,after)
                        assert after['article']['right']<=after['secondary']['left']+1, after
                    else:
                        assert before==after,(width,before,after)
                    print(f'{width} {theme}: article {before["article"]["width"]:.1f} -> {after["article"]["width"]:.1f}; contents {before["secondary"]["width"]:.1f} -> {after["secondary"]["width"]:.1f}',flush=True)
                    page.close()
            from check_classical_collapse import verify_browser
            verify_browser(browser, f'http://127.0.0.1:{server.server_port}')
            from check_franck_hertz_video import verify_browser as verify_fh_browser
            verify_fh_browser(browser, f'http://127.0.0.1:{server.server_port}')
            browser.close()
    finally:
        server.shutdown()

if __name__=='__main__': main()
