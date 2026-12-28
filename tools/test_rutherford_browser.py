"""Additive Rutherford browser gate; standalone and actual rendered tabs."""
import argparse
from pathlib import Path
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from threading import Thread
from playwright.sync_api import sync_playwright, expect
from test_interactive_browser import activate_frame
from rutherford_browser_geometry import geometry

ROOT=Path(__file__).resolve().parents[1]

def exercise(frame):
    expect(frame.locator('#bv')).to_have_text('40 fm')
    expect(frame.locator('#ev')).to_have_text('5.0 MeV')
    before=frame.locator('#plot').bounding_box()
    frame.locator('#b').focus(); frame.locator('#b').press('Home')
    expect(frame.locator('#theta')).to_have_text('180.0°')
    frame.locator('#energy').press('End')
    expect(frame.locator('#ev')).to_have_text('10.0 MeV')
    after=frame.locator('#plot').bounding_box()
    assert abs(before['width']-after['width'])<1 and abs(before['height']-after['height'])<1
    frame.locator('#reset').press('Enter')
    expect(frame.locator('#bv')).to_have_text('40 fm')
    expect(frame.locator('#ev')).to_have_text('5.0 MeV')
    sizes=frame.locator('.layout').evaluate('''e=>{let a=e.querySelector('svg').getBoundingClientRect(),b=e.querySelector('.controls').getBoundingClientRect();return {w:e.clientWidth,g:a.width,c:b.width,ax:a.x,bx:b.x,ay:a.y,by:b.y,ah:a.height,bh:b.height,wide:matchMedia('(min-width:621px)').matches,overflow:document.documentElement.scrollWidth>innerWidth+2}}''')
    assert not sizes['overflow'],sizes
    if sizes['wide']:
        assert abs(sizes['g']/sizes['w']-.78)<.01 and abs(sizes['c']/sizes['w']-.20)<.01,sizes
        assert abs(sizes['ay']+sizes['ah']/2-sizes['by']-sizes['bh']/2)<3,sizes
    else:
        assert sizes['by']>sizes['ay'] and sizes['g']>=.99*sizes['w'],sizes

def exercise_approved(frame):
    """Retain the original keyboard/layout checks and verify the approved presentation."""
    exercise(frame)
    geometry(frame, typography=True, lineweight=True)
    for b, energy in [(100,3),(100,10),(0,3),(0,10),(1,3)]:
        frame.locator('#b').fill(str(b))
        frame.locator('#energy').fill(str(energy))
        expect(frame.locator('#bv')).to_have_text(f'{b} fm')
        expect(frame.locator('#ev')).to_have_text(f'{energy:.1f} MeV')
        geometry(frame, typography=True, lineweight=True)
    frame.locator('#reset').click()
    expect(frame.locator('#bv')).to_have_text('40 fm')
    expect(frame.locator('#ev')).to_have_text('5.0 MeV')
    geometry(frame, typography=True, lineweight=True)

def main():
    p=argparse.ArgumentParser();p.add_argument('--html',type=Path);p.add_argument('--chromium');args=p.parse_args()
    root=args.html.resolve() if args.html else ROOT
    server=ThreadingHTTPServer(('127.0.0.1',0),partial(SimpleHTTPRequestHandler,directory=str(root)))
    Thread(target=server.serve_forever,daemon=True).start(); base=f'http://127.0.0.1:{server.server_port}'
    try:
        with sync_playwright() as pw:
            browser=pw.chromium.launch(executable_path=args.chromium,args=['--no-sandbox'])
            for width in (1100,820,375):
                for theme in ('light','dark'):
                    for zoom in (100,120):
                        page=browser.new_page(viewport={'width':round(width*100/zoom),'height':900},color_scheme=theme,device_scale_factor=zoom/100)
                        page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(base) else route.abort())
                        if args.html:
                            page.goto(base+'/_static/rutherford-interactive.html')
                        else:
                            page.set_content((ROOT/'_static/rutherford-interactive.html').read_text())
                        exercise_approved(page)
                        if args.html:
                            page.goto(base+'/Chapter_4/structure-of-the-atom.html')
                            expect(page.locator('figure#alpha-scattering-fig')).to_have_count(1)
                            fig=page.locator('figure#impact-parameter-fig'); expect(fig).to_have_count(1)
                            expect(fig.locator(':scope > figcaption')).to_be_visible()
                            expect(fig.locator('img')).to_be_visible()
                            frame=fig.locator('iframe'); expect(frame).to_have_attribute('title','Rutherford scattering')
                            tabs,panel,radio=activate_frame(page,frame)
                            expect(panel.locator('a[href*="rutherford-interactive.html"]')).to_be_visible()
                            exercise_approved(frame.element_handle().content_frame())
                            page.wait_for_function('''()=>{let f=document.querySelector('#impact-parameter-fig iframe');return f.clientHeight>0&&Math.abs(f.clientHeight-f.contentDocument.body.getBoundingClientRect().height)<=2}''')
                            tabs.locator('label').first.click(); expect(frame).not_to_be_visible()
                            activate_frame(page,frame)
                            page.wait_for_function('''()=>{let f=document.querySelector('#impact-parameter-fig iframe');return f.clientHeight>0&&Math.abs(f.clientHeight-f.contentDocument.body.getBoundingClientRect().height)<=2}''')
                        print(f'PASS {width} {theme} {zoom}% (viewport contraction)',flush=True);page.close()
            browser.close()
    finally: server.shutdown();server.server_close()
if __name__=='__main__':main()
