"""Standalone candidate responsiveness, actual keyboard controls and iframe fit."""
import os
from playwright.sync_api import sync_playwright,expect
from generate_moseley_interactive import HTML

def main(html_path=HTML):
    html=html_path.read_text()
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('MODERNPHYSICS_CHROMIUM') or None,args=['--no-sandbox'])
        for width in (1100,760,620,375):
            for theme in ('light','dark'):
                for zoom in (100,120):
                    page=browser.new_page(viewport={'width':round(width*100/zoom),'height':900},device_scale_factor=zoom/100,color_scheme=theme)
                    print(f"{html_path.parent.name}: {width}px {theme} {zoom}%",flush=True)
                    errors=[]; page.on('pageerror',lambda e:errors.append(str(e)))
                    page.route('**/*',lambda r:r.abort())
                    page.set_content(html)
                    expect(page.locator('#plot .point')).to_have_count(92)
                    expect(page.locator('#plot .guide')).to_have_count(2)
                    page.wait_for_function("()=>{let p=document.querySelector('#plot'),c=document.querySelector('#controls');return matchMedia('(max-width:480px),(max-device-width:600px)').matches||Math.abs(parseFloat(c.style.marginTop)-Math.max(0,(p.getBoundingClientRect().height-c.getBoundingClientRect().height)/2))<=2}")
                    g=page.evaluate("""()=>{let l=document.querySelector('#layout').getBoundingClientRect(),s=document.querySelector('#display').getBoundingClientRect(),p=document.querySelector('#plot').getBoundingClientRect(),c=document.querySelector('#controls').getBoundingClientRect();return {l:l.width,s:s.width,c:c.width,gap:c.left-s.right,center:Math.abs((p.top+p.bottom-c.top-c.bottom)/2),pt:p.top,ph:p.height,ct:c.top,ch:c.height,sb:s.bottom,scroll:document.documentElement.scrollWidth,v:document.documentElement.clientWidth,overflow:[...document.querySelectorAll('#controls select,#controls button,#controls fieldset')].some(e=>{let r=e.getBoundingClientRect();return r.left<c.left-1||r.right>c.right+1})}}""")
                    if page.evaluate('matchMedia("(max-width:480px),(max-device-width:600px)").matches'):assert g['ct']>=g['sb'],g
                    else:
                        assert abs(g['s']/g['l']-.78)<.01 and abs(g['c']/g['l']-.20)<.01 and abs(g['gap']/g['l']-.02)<.01,g
                        assert (g['center']<=3 if g['ch']<=g['ph'] else abs(g['ct']-g['pt'])<=3),g
                    assert g['scroll']<=g['v']+1 and not g['overflow'],g
                    for mode in ('frequency','root'):
                        page.locator('#scale-'+mode).focus();page.keyboard.press('Space')
                        expect(page.locator('#scale-'+mode)).to_be_checked()
                        clipped=page.evaluate("""()=>{const a=document.querySelector('#plot').getBoundingClientRect();return [...document.querySelectorAll('#plot text')].filter(t=>{const b=t.getBoundingClientRect();return b.left<a.left-1||b.right>a.right+1||b.top<a.top-1||b.bottom>a.bottom+1}).map(t=>({label:t.textContent,box:t.getBoundingClientRect().toJSON(),plot:a.toJSON()}))}""")
                        assert not clipped,(str(html_path),width,theme,zoom,mode,clipped)
                    page.locator('#series').select_option('L-alpha')
                    expect(page.locator('#plot .point')).to_have_count(23)
                    page.locator('#measurement').focus();page.keyboard.press('End')
                    expect(page.locator('#lambda')).to_have_text('1.287')
                    expect(page.locator('#z')).to_have_text('79')
                    page.locator('#guides').uncheck()
                    expect(page.locator('#plot .guide')).to_have_count(0)
                    page.locator('#series').select_option('K-beta')
                    expect(page.locator('#plot .point')).to_have_count(13)
                    expect(page.locator('#lambda')).to_have_text('—')
                    for index in (0,1,0):
                        point=page.locator('#plot .point').nth(index)
                        hit=point.locator('.hit')
                        hit.scroll_into_view_if_needed()
                        box=hit.bounding_box(); identity=point.get_attribute('data-id')
                        page.mouse.click(box['x']+box['width']/2,box['y']+box['height']/2)
                        expect(page.locator('#measurement')).to_have_value(identity)
                    expect(page.locator('#lambda')).to_have_text('7.912')
                    page.locator('#reset').click()
                    expect(page.locator('#plot .point')).to_have_count(92)
                    expect(page.locator('#plot .guide')).to_have_count(2)
                    expect(page.locator('#scale-root')).to_be_checked()
                    expect(page.locator('#lambda')).to_have_text('—')
                    assert not errors,errors
                    page.close()
        page=browser.new_page(viewport={'width':1000,'height':900})
        page.set_content('<iframe id="candidate" style="width:700px;height:100px;border:0;display:none"></iframe>')
        page.evaluate("(html)=>document.querySelector('iframe').srcdoc=html",html)
        page.locator('#candidate').evaluate("(el)=>el.style.display='block'")
        frame=page.frame_locator('#candidate')
        expect(frame.locator('#plot .point')).to_have_count(92)
        fit="""()=>{const f=document.querySelector('iframe'),m=f.contentDocument?.querySelector('main');return m&&Math.abs(f.clientHeight-Math.ceil(m.getBoundingClientRect().height))<=2}"""
        page.wait_for_function(fit);frame.locator('summary').click();page.wait_for_function(fit)
        browser.close()
    print('16 responsive cases, keyboard, plot-label containment and iframe resize passed.')

if __name__=='__main__':main()
