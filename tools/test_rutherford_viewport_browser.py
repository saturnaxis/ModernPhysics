"""Candidate-only browser regression; leaves accepted integration tests intact."""
import argparse
from pathlib import Path
from playwright.sync_api import sync_playwright, expect
from test_rutherford_browser import exercise
from rutherford_browser_geometry import geometry

ROOT = Path(__file__).resolve().parents[1]
CANDIDATE = ROOT / 'Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.html'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--chromium')
    parser.add_argument('--typography',action='store_true')
    parser.add_argument('--lineweight',action='store_true')
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chromium, args=['--no-sandbox'])
        for width in (1100, 820, 375):
            for theme in ('light', 'dark'):
                for zoom in (100, 120):
                    page = browser.new_page(viewport={'width':round(width*100/zoom),'height':900},
                                            color_scheme=theme, device_scale_factor=zoom/100)
                    errors = []
                    page.on('pageerror', lambda err: errors.append(str(err)))
                    candidate = CANDIDATE.with_name('rutherford-interactive-v1.3.06.04.02.02.html') if args.lineweight else CANDIDATE.with_name('rutherford-interactive-v1.3.06.04.02.01.html') if args.typography else CANDIDATE
                    page.set_content(candidate.read_text())
                    exercise(page)  # Existing layout, keyboard, readouts and reset checks.
                    geometry(page, args.typography or args.lineweight, args.lineweight)
                    # Worst upper edge and head-on limits, with real input events.
                    for b, energy in [(100,3),(100,10),(0,3),(0,10),(1,3)]:
                        page.locator('#b').fill(str(b))
                        page.locator('#energy').fill(str(energy))
                        expect(page.locator('#bv')).to_have_text(f'{b} fm')
                        expect(page.locator('#ev')).to_have_text(f'{energy:.1f} MeV')
                        geometry(page, args.typography or args.lineweight, args.lineweight)
                    page.locator('#reset').click()
                    expect(page.locator('#bv')).to_have_text('40 fm')
                    assert not errors, errors
                    page.close()
                    print(f'PASS candidate {width}px {theme} {zoom}% viewport contraction',flush=True)
        browser.close()

if __name__=='__main__':
    main()
