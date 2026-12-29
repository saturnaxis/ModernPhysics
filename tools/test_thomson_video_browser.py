"""Verify actual rendered book geometry and focus; no simulated media playback."""
import argparse
import re
import json
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from threading import Thread
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

def main():
    p=argparse.ArgumentParser(); p.add_argument('--html',required=True,type=Path); p.add_argument('--chromium'); args=p.parse_args()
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
                        def route(r):
                            if r.request.url.startswith(base+'/'): r.continue_()
                            elif r.request.url=='https://www.youtube.com/embed/JUJPyQtoB5E': r.fulfill(status=200,content_type='text/html',body='<html><body>Layout fixture only</body></html>')
                            else: r.abort()
                        page.route('**/*',route)
                        page.goto(base+'/Chapter_4/structure-of-the-atom.html',wait_until='load')
                        page.evaluate('(theme)=>document.documentElement.dataset.theme=theme',theme)
                        frame=page.locator('iframe[src="https://www.youtube.com/embed/JUJPyQtoB5E"]')
                        expect(frame).to_have_count(1)
                        frame.scroll_into_view_if_needed()
                        expect(frame).to_be_visible()
                        box=page.locator('.admonition.tip').filter(has=frame)
                        expect(box).to_have_count(1)
                        expect(box.locator('.admonition-title')).to_have_text(re.compile(r"^Watch: Thomson['’]s Plum Pudding Model of the Atom \(2:16\)$"))
                        g=frame.evaluate("""f=>{
                        const a=f.closest('.admonition'),r=f.getBoundingClientRect(),b=a.getBoundingClientRect(),s=getComputedStyle(a);
                        const cl=b.left+parseFloat(s.borderLeftWidth)+parseFloat(s.paddingLeft),cr=b.right-parseFloat(s.borderRightWidth)-parseFloat(s.paddingRight);
                        const ancestors=[];
                        for(let e=f;e && e!==a.parentElement;e=e.parentElement){
                            const c=getComputedStyle(e),q=e.getBoundingClientRect();
                            ancestors.push({tag:e.tagName,classes:e.className,left:q.left,right:q.right,width:q.width,display:c.display,float:c.cssFloat,marginLeft:c.marginLeft,marginRight:c.marginRight,paddingLeft:c.paddingLeft,paddingRight:c.paddingRight,boxSizing:c.boxSizing});
                        }
                        return {w:r.width,h:r.height,l:r.left,r:r.right,cl,cr,ancestors};
                        }""")
                        try:
                            assert abs(g['w']/g['h']-16/9)<.02,g
                            assert abs(g['w']-min(720,g['cr']-g['cl']))<2,g
                            assert abs(g['l']+g['r']-g['cl']-g['cr'])<2,g
                            assert g['l']>=g['cl']-1 and g['r']<=g['cr']+1,g
                            credit=box.get_by_role('link',name='Derek Muller (Veritasium)')
                            fallback=box.get_by_role('link',name='Watch directly on YouTube')
                            expect(credit).to_be_visible(); expect(fallback).to_be_visible()
                            credit.focus(); page.keyboard.press('Tab'); expect(fallback).to_be_focused()
                            assert box.evaluate('(el)=>el.scrollWidth<=el.clientWidth+1')
                            print(f'Thomson {width}px {theme} {zoom}%: {g["w"]:.1f} x {g["h"]:.1f}',flush=True)
                        except Exception:
                            diagnostic=Path(os.environ.get('MP_BROWSER_DIAGNOSTICS','browser-diagnostics'))
                            diagnostic.mkdir(parents=True,exist_ok=True)
                            stem=diagnostic/f'thomson-{width}-{theme}-{zoom}'
                            print(json.dumps({'width':width,'theme':theme,'zoom':zoom,'geometry':g},indent=2),flush=True)
                            stem.with_suffix('.json').write_text(json.dumps(g,indent=2))
                            page.screenshot(path=str(stem.with_suffix('.png')))
                            raise
                        page.close()
            browser.close()
    finally: server.shutdown()

if __name__=='__main__': main()
