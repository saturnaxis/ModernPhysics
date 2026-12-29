"""Candidate-only responsive/keyboard and same-origin iframe verification."""
from playwright.sync_api import sync_playwright,expect
from test_rutherford_detector_toggle import HTML

def main():
    html=HTML.read_text()
    with sync_playwright() as p:
        browser=p.chromium.launch(args=['--no-sandbox'])
        for width in (1100,760,620,375):
            for theme in ('light','dark'):
                for zoom in (100,120):
                    page=browser.new_page(viewport={'width':round(width*100/zoom),'height':900},device_scale_factor=zoom/100,color_scheme=theme)
                    errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route('**/*',lambda r:r.abort())
                    page.set_content(html)
                    expect(page.locator('#interval')).to_have_text('55°–65°')
                    expect(page.locator('#plot #countCurve')).to_have_count(1)
                    g=page.evaluate("""()=>{let l=document.querySelector('#layout').getBoundingClientRect(),s=document.querySelector('#science').getBoundingClientRect(),c=document.querySelector('#controls').getBoundingClientRect();return {l:l.width,s:s.width,c:c.width,gap:c.left-s.right,center:Math.abs((s.top+s.bottom-c.top-c.bottom)/2),st:s.top,ct:c.top,sb:s.bottom,ch:c.height,sh:s.height,scroll:document.documentElement.scrollWidth,v:document.documentElement.clientWidth}}""")
                    if page.evaluate('matchMedia("(max-width:480px), (max-device-width:600px)").matches'):assert g['ct']>=g['sb'],g
                    else:
                        assert abs(g['s']/g['l']-.78)<.01 and abs(g['c']/g['l']-.20)<.01 and abs(g['gap']/g['l']-.02)<.01,g
                        if g['ch']<=g['sh']:assert g['center']<=3,g
                        else:assert abs(g['ct']-g['st'])<=3,g
                    assert g['scroll']<=g['v']+1,g
                    for key in ('Home','End'):
                        page.locator('#angle').focus();page.keyboard.press(key)
                        expect(page.locator('#interval')).to_have_text('20°–30°' if key=='Home' else '170°–180°')
                        clipped=page.evaluate("""()=>[...document.querySelectorAll('svg text')].filter(t=>{const b=t.getBBox(),v=t.ownerSVGElement.viewBox.baseVal;return b.x<-1||b.y<-1||b.x+b.width>v.width+1||b.y+b.height>v.height+1}).map(t=>t.textContent)""")
                        assert not clipped,clipped
                    first=page.locator('#count').inner_text()
                    expect(page.locator('#target-Au')).to_be_checked()
                    assert page.locator('#target').evaluate("(el)=>el.getBoundingClientRect().top < document.querySelector('#angle').getBoundingClientRect().top")
                    page.locator('#target-Pt + span').click()
                    expect(page.locator('#target-Pt')).to_be_checked()
                    page.locator('#target-Pt').focus()
                    page.keyboard.press('ArrowRight')
                    expect(page.locator('#target-Ag')).to_be_checked()
                    assert page.locator('#count').inner_text()!=first
                    page.locator('#energy').focus();page.keyboard.press('End')
                    expect(page.locator('#energyValue')).to_have_text('7.0 MeV')
                    page.locator('#thickness').focus();page.keyboard.press('End')
                    expect(page.locator('#thicknessValue')).to_have_text('100 nm')
                    page.locator('#reset').click()
                    expect(page.locator('#interval')).to_have_text('55°–65°')
                    expect(page.locator('#target-Au')).to_be_checked()
                    assert not errors,errors
                    page.close()
        page=browser.new_page(viewport={'width':1000,'height':900})
        page.set_content('<iframe id="candidate" style="width:700px;height:100px;border:0;display:none"></iframe>')
        page.evaluate("(html)=>document.querySelector('iframe').srcdoc=html",html)
        page.locator('#candidate').evaluate("(el)=>el.style.display='block'")
        frame=page.frame_locator('#candidate')
        expect(frame.locator('#interval')).to_have_text('55°–65°')
        fit="""()=>{const f=document.querySelector('iframe'),m=f.contentDocument?.querySelector('main');return m&&Math.abs(f.clientHeight-Math.ceil(m.getBoundingClientRect().height))<=2}"""
        page.wait_for_function(fit);frame.locator('summary').click();page.wait_for_function(fit)
        browser.close()
    print('16 viewport/theme/zoom cases and same-origin iframe resizing passed.')
if __name__=='__main__':main()
