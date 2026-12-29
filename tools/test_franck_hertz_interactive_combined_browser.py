"""Responsive, interactive state, keyboard and reset checks for candidate only."""
from pathlib import Path
from playwright.sync_api import sync_playwright,expect
from generate_franck_hertz_interactive_combined import CAND

def main():
    html=(CAND/'franck-hertz-interactive.html').read_text()
    with sync_playwright() as p:
        browser=p.chromium.launch(args=['--no-sandbox'])
        for width in (1100,760,620,375):
            for theme in ('light','dark'):
                for zoom in (100,120):
                    page=browser.new_page(viewport={'width':round(width*100/zoom),'height':900},device_scale_factor=zoom/100,color_scheme=theme)
                    page.route('**/*',lambda route: route.abort())
                    errors=[]; page.on('pageerror',lambda err:errors.append(str(err)))
                    page.set_content(html)
                    expect(page.locator('#outcome')).to_have_text('Rejected')
                    expect(page.locator('#events')).to_have_text('2')
                    expect(page.locator('#energy')).to_have_text('0.20 eV')
                    expect(page.locator('#fraction')).to_have_text('0.0%')
                    # Exact layout and independent control alignment.
                    g=page.evaluate("""()=>{let l=document.querySelector('#layout').getBoundingClientRect(),s=document.querySelector('#science').getBoundingClientRect(),c=document.querySelector('#controls').getBoundingClientRect();return {l:l.width,s:s.width,c:c.width,gap:c.left-s.right,center:Math.abs((s.top+s.bottom-c.top-c.bottom)/2),st:s.top,cb:c.bottom,sb:s.bottom,ct:c.top,ch:c.height,sh:s.height,scroll:document.documentElement.scrollWidth,v:document.documentElement.clientWidth}}""")
                    if page.evaluate('matchMedia("(max-width:480px), (max-device-width:600px)").matches'):
                        assert g['ct']>=g['sb'],g
                    else:
                        assert abs(g['s']/g['l']-.78)<.01 and abs(g['c']/g['l']-.20)<.01,g
                        assert abs(g['gap']/g['l']-.02)<.01,g
                        if g['ch']<=g['sh']: assert g['center']<=3,g
                        else: assert abs(g['ct']-g['st'])<=3,g
                    assert g['scroll']<=g['v']+1,g
                    clipped=page.evaluate("""()=>[...document.querySelectorAll('svg text')].filter(t=>{let b=t.getBBox(),v=t.ownerSVGElement.viewBox.baseVal;return b.x<-1||b.y<-1||b.x+b.width>v.width+1||b.y+b.height>v.height+1}).map(t=>t.textContent)""")
                    assert not clipped,clipped
                    # Title bounding boxes must not overlap on narrow layouts.
                    assert page.locator('#plot').evaluate("""el=>{const [a,b]=el.querySelectorAll('text');const x=a.getBBox(),y=b.getBBox();return x.x+x.width<=y.x}""")
                    slider=page.locator('#voltage');slider.focus();page.keyboard.press('Home')
                    expect(page.locator('#outcome')).to_have_text('No acceleration')
                    page.keyboard.press('End');expect(page.locator('#events')).to_have_text('3')
                    page.locator('#reset').click();expect(page.locator('#voltageValue')).to_have_text('10.0 V')
                    page.locator('#play').click();expect(page.locator('#play')).to_have_text('Pause electron')
                    expect(page.locator('#outcome')).to_have_text('In transit')
                    page.locator('#play').click();expect(page.locator('#play')).to_have_text('Play electron')
                    expect(page.locator('#plot .historical-point')).to_have_count(29)
                    expect(page.locator('#plot #modelCurve')).to_have_count(1)
                    expect(page.locator('button')).to_have_count(2)
                    page.locator('#reset').click();expect(page.locator('#outcome')).to_have_text('Rejected')
                    assert not errors,errors
                    page.close()
        page=browser.new_page(viewport={'width':1000,'height':900})
        page.set_content('<iframe id="candidate" style="width:700px;height:100px;border:0;display:none"></iframe>')
        page.evaluate("(html)=>document.querySelector('iframe').srcdoc=html",html)
        page.locator('#candidate').evaluate("(el)=>el.style.display='block'")
        frame=page.frame_locator('#candidate')
        expect(frame.locator('#outcome')).to_have_text('Rejected')
        page.wait_for_function("""()=>{const f=document.querySelector('iframe'),m=f.contentDocument?.querySelector('main');return m&&Math.abs(f.clientHeight-Math.ceil(m.getBoundingClientRect().height))<=2}""")
        frame.locator('summary').click()
        page.wait_for_function("""()=>{const f=document.querySelector('iframe'),m=f.contentDocument?.querySelector('main');return m&&Math.abs(f.clientHeight-Math.ceil(m.getBoundingClientRect().height))<=2}""")
        page.close()
        browser.close()
    print('16 candidate viewport/theme/zoom cases and same-origin iframe activation/expansion passed.')
if __name__=='__main__':main()
