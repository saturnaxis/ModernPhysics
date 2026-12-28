"""Responsive complementary hydrogen tabs: native activation and intrinsic aspect."""
import argparse
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from threading import Thread
from playwright.sync_api import sync_playwright, expect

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
                        fig=page.locator('figure#hydrogen-spectrum-fig')
                        expect(fig).to_have_count(1)
                        tabs=fig.locator(':scope > .sd-tab-set')
                        radios=tabs.locator(':scope > input[type=radio]')
                        labels=tabs.locator(':scope > label.sd-tab-label')
                        panels=tabs.locator(':scope > .sd-tab-content')
                        expect(radios).to_have_count(3)
                        expect(labels).to_have_text(['Calculated spectrum', 'Transitions', 'Original illustration'])
                        expect(radios.nth(0)).to_be_checked()
                        expect(radios.nth(1)).not_to_be_checked()
                        expect(fig.locator(':scope > figcaption')).to_have_count(1)
                        for i in (0,1,2,0):
                            if not radios.nth(i).is_checked(): labels.nth(i).click()
                            expect(radios.nth(i)).to_be_checked()
                            for j in range(3):
                                if j!=i: expect(panels.nth(j)).not_to_be_visible()
                            panel=panels.nth(i)
                            img=panel.locator('img.etamu-fit-figure')
                            expect(img).to_have_count(1)
                            img.scroll_into_view_if_needed()
                            expect(img).to_be_visible()
                            expect(fig.locator(':scope > figcaption')).to_be_visible()
                            g=panel.evaluate('''p=>{const i=p.querySelector('img'),a=i.getBoundingClientRect(),b=p.getBoundingClientRect(),s=getComputedStyle(p);const left=b.left+parseFloat(s.borderLeftWidth)+parseFloat(s.paddingLeft),right=b.right-parseFloat(s.borderRightWidth)-parseFloat(s.paddingRight);return {loaded:i.complete&&i.naturalWidth>0,w:a.width,h:a.height,left:a.left,right:a.right,pl:left,pr:right,nw:i.naturalWidth,nh:i.naturalHeight,viewport:innerWidth,vh:innerHeight,alt:i.alt}}''')
                            assert g['loaded'] and g['alt'],g
                            ratio=g['nw']/g['nh']
                            assert abs(g['w']/g['h']-ratio)<.02,g
                            assert abs(g['w']-min(g['pr']-g['pl'],g['nw'],.6*g['vh']*ratio))<3,g
                            assert abs((g['left']+g['right'])/2-(g['pl']+g['pr'])/2)<3,g
                            assert g['left']>=max(0,g['pl'])-2 and g['right']<=min(g['pr'],g['viewport'])+2,g
                            print(f'{width}px {theme} {zoom}% viewport contraction, tab {i}: {g["w"]:.1f} × {g["h"]:.1f}',flush=True)
                        page.close()
            browser.close()
    finally:
        server.shutdown()

if __name__=='__main__':main()
