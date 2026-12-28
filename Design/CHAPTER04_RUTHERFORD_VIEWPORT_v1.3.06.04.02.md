# Rutherford interactive viewport optimization — v1.3.06.04.02

Status: candidate pending author acceptance. The accepted v1.3.06.03 interactive and integrated copy remain byte-identical. No notebook, science, accepted art, frame resizing code, reading metadata or accepted baseline changes. The candidate and its SHA-256 are recorded separately in CHAPTER04_RUTHERFORD_VIEWPORT_CANDIDATE.json; this is not a new accepted baseline.

## Geometry

The accepted SVG had 620 × 380 units of plot space with nucleus at (365, 210) and 1.5 SVG units/fm. It displayed approximately x = ±206.7 fm and y = ±126.7 fm. The accessible impact parameter is nonnegative (0–100 fm). For the existing repulsive model, y = b(d + a exp(u))/d, with a and d positive, so every accessible trajectory stays at or above y=0. At b=100 fm and K=3 MeV the closest-approach y is about 135.46 fm: outside the old plot's upper limit.

The candidate preserves 620 plot units of width, narrows x to [-160, 150] fm, and sets y to [-25, 160] fm. Both axes use exactly 2 SVG units/fm (33.3% larger linear scale at equal rendered width). ViewBox 700 × 430 instead of 700 × 440, preserving roughly the original graph height; plot rect 55,20,620,370. Negative-y depth decreases by about 80.3%. Keep the origin and physical trajectory consistent; use the same fixed view for every control setting. The upper margin at worst closest approach is 49.09 SVG units. The nucleus marker, perpendicular impact parameter, closest-distance segment and labels use the corrected coordinate mapping. The outgoing marker remains thick and open; select its endpoints on the visible outgoing branch at least 20 SVG units inside the clip rectangle. Infinite trajectories necessarily exit the finite viewport; the displayed portion is continuous and includes closest approach and directional information.

## Preview and independent review

Open Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.html locally in a browser; no external dependencies. Default b=40 fm, K=5 MeV. Also review b=100 fm, K=3 MeV, b=0 fm, K=3 and 10 MeV. The actual plotted SVG can be reproduced with node tools/export_rutherford_viewport_preview.js comparison.svg and inkscape comparison.svg --export-type=png --export-filename=comparison.png. The export uses the actual inline JS render functions of old and new HTML, not a second physics model; it shows plot-only comparisons in light theme, not live browser UI screenshots.

Author acceptance checklist:

- [ ] Reduced negative-y area and larger plot scale at realistic JupyterBook widths.
- [ ] Closest approach and outgoing direction remain visible, including b=100 fm, K=3 MeV.
- [ ] Equal axes, existing graphical conventions, readable labels and open arrows.
- [ ] Existing right-hand controls, readouts, reset, mobile stacking and light/dark appearance.

## Verification

Run node tools/test_rutherford_viewport.js (checks model byte identity, controls markup, candidate fingerprint, all 101 × 71 discrete slider combinations, continuous visible path, minimum 20-unit inset for arrow endpoints, equal scaling, readouts and reset). All 7,171 combinations passed; max closest-approach y 135.45564 fm, minimum closest-approach margin 49.08872 SVG units, minimum outgoing marker segment 24.00008 SVG units. The prior signed-parameter cross-language model test remains unchanged. The new candidate browser test reuses the existing layout, keyboard, readout and reset exercise and adds five limiting settings plus label/marker viewport and equal-axis checks over 12 viewport/theme/contraction cases. Browser executable unavailable locally; actual browser/zoom checks remain pending. No hosted acceptance claimed.

The next subrelease v1.3.06.04.03 is a separate approval-gated promotion; no accepted fingerprints have been refreshed in this candidate release.
