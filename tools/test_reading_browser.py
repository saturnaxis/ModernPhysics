"""Check publication position, responsive layout and accessible inert markup."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / '_ext'))
from etamu_reading_metadata import chapter_paths, EXAMPLE_BASELINE, load_revision_registry

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--chromium')
    parser.add_argument('--chapter', type=int, choices=range(1, 13), action='append',
                        help='development only: restrict reading checks to selected chapters')
    args = parser.parse_args()
    paths = chapter_paths(ROOT)
    dates = load_revision_registry(ROOT, paths)
    selected = [(path, count) for path, count in zip(paths, EXAMPLE_BASELINE)
                if not args.chapter or int(Path(path).parts[0].split("_")[1]) in args.chapter]
    if args.chapter and len(selected) != len(set(args.chapter)):
        raise ValueError("requested chapter missing from reading inventory")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium, args=['--no-sandbox'])
        for width in (1440, 820, 375):
            for theme in ('light', 'dark'):
                page = browser.new_page(viewport={'width': width, 'height': 900}, color_scheme=theme)
                page.route('http**/*', lambda route: route.abort())
                for path, count in selected:
                    page.goto((args.html.resolve() / Path(path).with_suffix('.html')).as_uri(), wait_until='domcontentloaded')
                    page.evaluate('(theme) => document.documentElement.dataset.theme = theme', theme)
                    banner = page.get_by_role('region', name='Chapter reading estimates')
                    expect(banner).to_have_count(1)
                    expect(banner).to_be_visible()
                    expect(banner.locator('.reading-metadata-description').nth(1)).to_have_text(
                        f'{count} example{"s" if count != 1 else ""} to study' if count else 'No worked examples')
                    expect(banner.locator('time')).to_have_count(int(path in dates))
                    if path in dates:
                        expect(banner.locator('time')).to_have_attribute('datetime', dates[path])
                    result = banner.evaluate("""e => {
                        const r=e.getBoundingClientRect(), css=getComputedStyle(e),
                          grid=e.querySelector('.reading-metadata-grid'), g=getComputedStyle(grid),
                          title=e.parentElement.querySelector('h1'),
                          items=[...grid.children], desc=e.querySelector('.reading-metadata-description'),
                          bg=css.backgroundColor, fg=getComputedStyle(desc).color;
                        const rgb=s=>s.match(/\d+/g).slice(0,3).map(Number),
                          lum=s=>rgb(s).map(v=>v/255).map(v=>v<=.04045?v/12.92:((v+.055)/1.055)**2.4)
                                  .reduce((a,v,i)=>a+v*[.2126,.7152,.0722][i],0);
                        return {width:r.width, overflow:e.scrollWidth>e.clientWidth+1,
                          titleBefore:!!title && !!(title.compareDocumentPosition(e)&Node.DOCUMENT_POSITION_FOLLOWING),
                          cols:g.gridTemplateColumns.split(' ').length, gridWidth:grid.clientWidth,
                          contrast:(Math.max(lum(bg),lum(fg))+.05)/(Math.min(lum(bg),lum(fg))+.05),
                          bg, tabStops:e.querySelectorAll('a,button,input,[tabindex]').length,
                          icons:[...e.querySelectorAll('svg')].every(s=>s.getAttribute('aria-hidden')==='true' && s.getAttribute('focusable')==='false'),
                          visible:items.every(i=>i.getBoundingClientRect().width>0)};
                    }""")
                    assert result['titleBefore'] and not result['overflow'] and result['visible'], (path, width, theme, result)
                    assert result['cols'] == (1 if width <= 480 or result['gridWidth'] <= 390 else 2), (path, width, theme, result)
                    assert result['contrast'] >= 4.5 and result['tabStops'] == 0 and result['icons'], (path, theme, result)
                    assert result['bg'] == ('rgb(37, 42, 50)' if theme == 'dark' else 'rgb(247, 248, 250)'), result
                print(f'PASS {width}px {theme}: {len(selected)} chapters', flush=True)
                page.close()
        browser.close()

if __name__ == '__main__':
    main()
