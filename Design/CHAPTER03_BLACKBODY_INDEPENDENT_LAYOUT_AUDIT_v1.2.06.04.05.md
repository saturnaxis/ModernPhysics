# Blackbody independent spectrum layout verification — v1.2.06.04.05

## Inputs and hosted v1.2.06.04.04 result

- `logs_141133224366.zip` and `book-validation(6).zip`, plus the exact v1.2.06.04.04 cumulative archive.
- Source and rendered HTML: 17 active pages, zero errors. Thebe cleanup: 20 pages scanned, 19 changed, 74 recognized scripts removed, zero errors. Physics, visual model and active Manim checks passed.
- 86/96 direct zoom-equivalent cases passed. Ten failures were confined to Blackbody Sandbox desktop and tablet at 80, 90, 100, 110 and 120%. All 24 cases for each other activity and all phone cases passed. Every failed case reported `Page.wait_for_function: Timeout 10000ms exceeded`, no page errors and no horizontal overflow.

## Exact failing predicate and independent layout defect

The v1.2.06.04.04 zoom test set `controls="aside"` and passed it to `document.querySelector(c)` inside `wait_for_function`. The earlier width measurement was scoped to the Sandbox grid but the alignment predicate was not. Parsing ALL TEN actual hosted `page.html` files confirms that the first aside belongs to `section#view-walk.hidden`, while the nonzero-height `#bkSpecCv` and the intended sidebar belong to active `section#view-sandbox`. The hidden Walkthrough aside has a zero bounding rectangle under the existing `.hidden{display:none !important}` rule. Consequently the predicate compared the visible graph center to the wrong, zero-height aside. This explains the deterministic failures rather than a slow browser or a missing asset. The old report did not capture the canvas/control centers; no measured old delta is claimed.

Separately, the hosted screenshots show a stretched spectrum region with blank area between its heading and plot. The previous nested subgrid allowed the tall controls to enlarge the shared canvas row. Replace those tracks with ordinary start-aligned independent columns. The graph stays in natural flow; a ResizeObserver schedules only a right-column offset computed from live canvas center and naturally sized controls. The offset is never applied to the left column. The compact right panel contains the same primary controls plus native View and The body disclosures (closed by default on wide screens, open on stacked phones). Expanded options remain reachable and do not shift the display. If the full expanded column is too tall to center above the grid origin, clamp its top to that origin instead of overlapping the toolbar or displacing the graph. The default compact panel must still meet the unchanged three-pixel gate; every other model, activity, media asset and existing script is unchanged. Preview contains identical shipped HTML; select Sandbox from Home to use it.

## New regression contracts

- Query both graph and controls within the same active layout; require positive visible bounds, same Sandbox ownership and absolute center difference strictly less than three pixels. Synthetic fixture explicitly places a hidden Walkthrough aside first.
- Enforce graph top within 12 pixels of spectrum-heading bottom, independent of control height; opening/closing advanced disclosures must not move the graph, and compact alignment must recover after closing.
- Retain 96 distinct direct cases (four activities × three devices × eight viewport-contraction levels) plus **24 independent manual Sandbox activation cases** (three devices × eight levels). Manual cases start in Home/menu, assert Sandbox is not selected, click its tab, assert active state and visible controls/canvas. Direct cases assert query-selected active state. All cases retain document/column overflow, visible-control clipping, error and width/stacking checks; no tolerance or timeout relaxation.
- Add actual graph and controls rectangle, center delta, section owner, heading rectangle, old first-aside candidate and control offset to failure diagnostics. Preserve screenshots, HTML, traces and existing embedded-tab/iframe checks. The new Node mock-DOM contract runs before book construction in CI and does not replace the browser gate.

## Local verification

| Check | Result |
|---|---|
| All ten captured hosted failure DOMs parsed | PASS: hidden first aside, active Sandbox canvas and intended aside |
| Node mock-DOM scoped selector, independent offset, expanded-height clamp, phone disclosure, mode change | PASS |
| JavaScript physics (actual shipped models) | PASS: photoelectric, blackbody, hydrogen, Compton |
| Figure model tests | PASS: Thomson, Balmer, zinc |
| Bremsstrahlung 4-level convergence and active single-cell source | PASS |
| Release-note and rendered-JS unit tests | PASS: 7 and 2 |
| Active source checker on reconstructed overlay | PASS: 17 pages, zero errors |
| Existing visual preservation checker on reconstructed overlay | PASS: 47 assets |
| Existing blackbody script bodies and IDs | PASS: all original scripts byte-identical and IDs retained; one isolated layout script added |
| Other three interactive files, Chapter 3 notebook, visual registry | PASS: byte-identical to v1.2.06.04.04 |
| Python and JavaScript syntax | PASS |
| Real browser matrix, actual browser zoom, rendered iframe/layout look and manual tab activation | NOT RUN locally: Playwright launch failed before cases; /usr/lib/chromium/chromium missing |

The full JupyterBook was not rebuilt locally. Source and model tests used a scratch overlay of the supplied base and relevant earlier release archives; hosted logs establish the previous full rendered/Colab/Thebe gates, not the new release. The current candidate still requires actual hosted Chromium results for the 96 + 24 cases, all rendered-tab checks and visual acceptance. No file was deployed; no consolidation or handoff. No deletions required relative to v1.2.06.02.
