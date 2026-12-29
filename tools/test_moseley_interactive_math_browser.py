"""Repeat original responsive/browser gate; check actual math outlines and containment."""
import os
from playwright.sync_api import sync_playwright,expect
import test_moseley_interactive_browser as prior
from generate_moseley_interactive_math import HTML

def main():
    prior.main(HTML)
    with sync_playwright() as p:
        browser=p.chromium.launch(executable_path=os.environ.get('MODERNPHYSICS_CHROMIUM') or None,args=['--no-sandbox'])
        for width in (1100,760,375,312):
            for theme in ('light','dark'):
                page=browser.new_page(viewport={'width':width,'height':900},color_scheme=theme)
                page.route('**/*',lambda r:r.abort())
                page.set_content(HTML.read_text())
                for mode in ('frequency','root'):
                    page.locator('#scale-'+mode).focus();page.keyboard.press('Space')
                    expect(page.locator('#scale-'+mode)).to_be_checked()
                    for label,container in (('#frequency-axis-math','#plot'),('#root-button-math','.choices label:first-child'),('#frequency-button-math','.choices label:last-child'),('#root-readout-math','.readouts')):
                        measured=page.locator(label).evaluate("""(el,selector)=>{const a=el.getBoundingClientRect(),b=document.querySelector(selector).getBoundingClientRect();return {ok:a.width>0&&a.height>0&&a.left>=b.left-1&&a.right<=b.right+1&&a.top>=b.top-1&&a.bottom<=b.bottom+1,path:!!el.querySelector('path')}}""",container)
                        assert measured['ok'] and measured['path'],(width,theme,mode,label,measured)
                page.close()
        browser.close()

if __name__=='__main__':main()
