"""Check accepted F05 native figure presentation at realistic content widths."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from figure_browser_geometry import MEASURE, assert_geometry

def main():
    p=argparse.ArgumentParser();p.add_argument('--html',type=Path,required=True);p.add_argument('--chromium');args=p.parse_args()
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(args.html.resolve())))
    Thread(target=server.serve_forever,daemon=True).start()
    base=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=args.chromium,args=['--no-sandbox'])
            for width in (1440,820,375):
                for theme in ('light','dark'):
                    for zoom in (100,120):
                        page=browser.new_page(viewport={'width':round(width*100/zoom),'height':900},color_scheme=theme,device_scale_factor=zoom/100)
                        page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
                        page.goto(base+'/Chapter_4/structure-of-the-atom.html',wait_until='load')
                        page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
                        fig=page.locator('figure#fraction-scattered-fig')
                        expect(fig).to_have_count(1)
                        tabs=fig.locator(':scope > .sd-tab-set')
                        radios=tabs.locator(':scope > input[type=radio]')
                        labels=tabs.locator(':scope > label.sd-tab-label')
                        panels=tabs.locator(':scope > .sd-tab-content')
                        expect(labels).to_have_text(['Figure','Interactive'])
                        expect(radios).to_have_count(2)
                        expect(radios.nth(0)).to_be_checked()
                        expect(panels.nth(1)).not_to_be_visible()
                        img=panels.nth(0).locator('img.etamu-fit-figure')
                        expect(img).to_have_count(1)
                        img.scroll_into_view_if_needed()
                        expect(img).to_be_visible()
                        expect(fig.locator(':scope > figcaption')).to_be_visible()
                        geometry=panels.nth(0).evaluate(MEASURE)
                        assert_geometry(geometry)
                        labels.nth(1).click()
                        expect(radios.nth(1)).to_be_checked()
                        expect(panels.nth(0)).not_to_be_visible()
                        iframe=panels.nth(1).locator('iframe[title="Rutherford scattering detector interactive"]')
                        expect(iframe).to_have_count(1)
                        iframe.scroll_into_view_if_needed()
                        expect(iframe).to_be_visible()
                        expect(panels.nth(1).get_by_role('link',name='Open the Rutherford detector interactive')).to_have_count(1)
                        frame=iframe.content_frame
                        expect(frame.locator('#interval')).to_have_text('55°–65°')
                        expect(frame.locator('#target-Au')).to_be_checked()
                        fit="""()=>{const f=document.querySelector('figure#fraction-scattered-fig iframe'),m=f.contentDocument?.querySelector('main');return m&&Math.abs(f.clientHeight-Math.ceil(m.getBoundingClientRect().height))<=2}"""
                        page.wait_for_function(fit)
                        g=iframe.evaluate("""f=>{const d=f.contentDocument,l=d.querySelector('#layout').getBoundingClientRect(),s=d.querySelector('#science').getBoundingClientRect(),c=d.querySelector('#controls').getBoundingClientRect(),r=f.getBoundingClientRect(),p=f.parentElement.getBoundingClientRect();return {l:l.width,s:s.width,c:c.width,gap:c.left-s.right,ct:c.top,sb:s.bottom,st:s.top,center:Math.abs((s.top+s.bottom-c.top-c.bottom)/2),ch:c.height,sh:s.height,stack:f.contentWindow.matchMedia("(max-width:480px), (max-device-width:600px)").matches,scroll:d.documentElement.scrollWidth,v:d.documentElement.clientWidth,left:r.left,right:r.right,pl:p.left,pr:p.right}}""")
                        assert g['scroll']<=g['v']+1 and g['left']>=g['pl']-2 and g['right']<=g['pr']+2,g
                        if g['stack']: assert g['ct']>=g['sb'],g
                        else:
                            assert abs(g['s']/g['l']-.78)<.01 and abs(g['gap']/g['l']-.02)<.01 and abs(g['c']/g['l']-.20)<.01,g
                            assert (g['center']<=3 if g['ch']<=g['sh'] else abs(g['ct']-g['st'])<=3),g
                        frame.locator('#target-Au').focus()
                        frame.locator('#target-Au').press('ArrowRight')
                        expect(frame.locator('#target-Pt')).to_be_checked()
                        frame.locator('#angle').press('End')
                        expect(frame.locator('#interval')).to_have_text('170°–180°')
                        frame.locator('#reset').click()
                        expect(frame.locator('#target-Au')).to_be_checked()
                        expect(frame.locator('#interval')).to_have_text('55°–65°')
                        frame.locator('summary').click()
                        page.wait_for_function(fit)
                        labels.nth(0).click()
                        expect(radios.nth(0)).to_be_checked()
                        expect(panels.nth(1)).not_to_be_visible()
                        expect(img).to_be_visible()
                        restored=panels.nth(0).evaluate(MEASURE)
                        assert_geometry(restored)
                        assert abs(restored['w']-geometry['w'])<3 and abs(restored['h']-geometry['h'])<3
                        print(f'{width}px {theme} {zoom}%: native static/interactive/static, geometry, keyboard and resizing passed',flush=True)
                        page.close()
            browser.close()
    finally:
        server.shutdown()

if __name__=='__main__':main()
