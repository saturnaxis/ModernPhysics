"""Check accepted F05 native figure presentation at realistic content widths."""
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
                        fig=page.locator('figure#fraction-scattered-fig')
                        expect(fig).to_have_count(1)
                        img=fig.locator('img.custom-wide-figure')
                        expect(img).to_have_count(1)
                        img.scroll_into_view_if_needed()
                        expect(img).to_be_visible()
                        expect(fig.locator('figcaption')).to_be_visible()
                        geometry=fig.evaluate('''f=>{const i=f.querySelector('img'), a=i.getBoundingClientRect(), b=f.getBoundingClientRect();return {loaded:i.complete&&i.naturalWidth>0, w:a.width,h:a.height,left:a.left,right:a.right,fl:b.left,fr:b.right,fw:b.width,nw:i.naturalWidth,nh:i.naturalHeight,viewport:innerWidth,alt:i.alt}}''')
                        assert geometry['loaded'] and geometry['alt'],geometry
                        assert abs(geometry['w']/geometry['h']-geometry['nw']/geometry['nh'])<.02,geometry
                        assert abs(geometry['w']-min(geometry['fw'],900))<3,geometry
                        assert geometry['left']>=max(0,geometry['fl'])-2 and geometry['right']<=min(geometry['fr'],geometry['viewport'])+2,geometry
                        print(f'{width}px {theme} {zoom}% viewport contraction: {geometry["w"]:.1f} × {geometry["h"]:.1f}',flush=True)
                        page.close()
            browser.close()
    finally:
        server.shutdown()

if __name__=='__main__':main()
