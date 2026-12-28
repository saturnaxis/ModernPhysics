# Rutherford interactive typography refinement — v1.3.06.04.02.01

The author indicated that the v1.3.06.04.02 viewport is better but text should be larger and requested implementation of the proposed refinement. This is a new acceptance candidate, not a promotion of any accepted assets. The preceding candidate and the accepted active HTML remain byte-identical.

| Element | Prior | Revised |
|---|---:|---:|
| Axis titles and diagram annotations | 16 SVG units | 22 SVG units |
| Tick labels | 13 SVG units | 18 SVG units |
| Controls/readouts and explanatory text | 0.9 rem | 1 rem (16 CSS px by default) |

Keep the plot domain x=[-160,150] fm, y=[-25,160] fm, and exactly 2 SVG units/fm on both axes. Preserve its 620 × 370 plot rectangle; shift it 15 SVG units right (left=70) and extend the outer viewBox from 700 × 430 to 720 × 450 to clear tick labels and axis titles. At equal rendered graph width the extra margins reduce the plotted scale by approximately 2.8% relative to the preceding candidate, still about 29.6% larger than the original accepted viewport. At 490 CSS pixels graph width the 22-unit label displays at roughly 15.0 CSS pixels (previous 16-unit label 11.2 CSS pixels), and ticks at 12.25 CSS pixels (previous 9.1 CSS pixels). Axis and marker appearance preserved. Position r_min on the left of its construction line, and adjust the impact parameter label and nucleus label to allow clearance near head-on and higher-energy settings. Control markup and readouts remain identical; enable wrapping within the existing control column. No added UI text and no science change.

## Verification and preview

The original viewport test is unchanged in default behavior; the added --typography option runs the full 7,171 state trajectory/arrow/closest-approach checks and conservative coordinate-based text clearance bounds. A separate browser mode runs the original responsive controls/geometry checks, individual SVG label bounds and pairwise label intersections, computed font sizes, and control panel overflow checks. Actual Chromium executable unavailable locally; browser checks remain mandatory in CI. The source and previous candidate hashes are checked against separate registries.

Open Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.01.html in a browser to review. Reproduce the static preview from the actual inline JS-generated SVG with node tools/export_rutherford_viewport_preview.js comparison.svg --typography and inkscape comparison.svg --export-type=png --export-filename=comparison.png. The preview compares the default and maximum accessible closest-approach y settings. It is a plot-only light-theme render, not a live browser screenshot.

## Acceptance

- [ ] Larger diagram and axis typography are readable at constrained content widths.
- [ ] Labels and tick text do not collide or clip; trajectories, arrows and closest approach remain visible.
- [ ] Control-panel text and readouts are readable without altering 78/2/20 proportions.
- [ ] Mobile stacking, light/dark and reset behavior remain appropriate.

Explicit author acceptance of the latest candidate is required before v1.3.06.04.03 promotes it to the active interactive path and refreshes the affected accepted fingerprint. All accepted static figures, 64 fingerprints, reading-time metadata, notebook content and strict gates remain unchanged.
