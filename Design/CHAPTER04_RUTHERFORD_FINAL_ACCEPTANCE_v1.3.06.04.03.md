# Final Rutherford interactive acceptance and integration — v1.3.06.04.03

## Author acceptance (2026-12-28)

The author explicitly approved all four final criteria for v1.3.06.04.02.02: trajectory linewidth and open arrowhead scale; nucleus and closest-approach marker sizes; subordinate construction lines and grid; overall graphical balance and typography. Pending criteria: none. Requested revisions: none. The author had previously reported the optimized viewport was better and requested larger text; after the typography refinement the author confirmed the text was fixed and requested larger lines and markers. The final review accepts the combined revised viewport, typography and line/marker presentation; the subsequent v1.3.06.04.03 implementation request authorizes byte-for-byte integration. Original v1.3.06.03 visual acceptance and v1.3.06.04 integration remain historical records. This author acceptance does not certify hosted browser verification.

## Exact promotion and protected properties

Promote Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.02.html byte-for-byte to _static/rutherford-interactive.html (same existing iframe and fallback path). New SHA-256: 5ec19764f8b2adde7cf754f68ff4208b23b8ec299d9293104600906740ffdfdd. Historical integrated SHA-256: 1287b6264fc5a1f94057ef7ca54844d016b871b861317811ef1fcab4999827e1, retained in the original accepted candidate file and acceptance history. Both earlier viewport/typography candidates and their registries remain unchanged as historical candidate records. The new accepted baseline is authoritative for the active asset.

| Graphical property | Accepted value |
|---|---|
| Physical viewport | x = -160 to 150 fm; y = -25 to 160 fm |
| Isotropic graph scale | 2 SVG units/fm |
| SVG viewBox | 0 0 720 450 |
| Axis titles / labels, ticks | 22 / 18 SVG units |
| Controls/readouts and explanatory text | 1 rem (16 CSS px default) |
| Curve / arrow, construction, grid strokes | 3.5 / 1.5 / 1.2 SVG units |
| Closest-approach / nucleus radius | 5.5 / 8 SVG units |
| Open arrow marker viewport | 31.5 × 31.5 SVG units |
| Graph / gap / controls | 78/2/20 with unchanged mobile stacking |

Only the active interactive fingerprint is refreshed; the other 63 existing fingerprints are unchanged and one new accepted candidate file fingerprint is added (65 protection checks total: 51 Chapter 3, 12 Chapter 4 files and 2 Chapter 4 notebook presentation blocks). F03/F04 static figures, reference model, original accepted HTML, frame resize script, notebook, reading banner and revision metadata remain exactly unchanged. The scientific model and controls are byte-identical to the original interactive model and markup. Existing protected presentation blocks use the same native figure/interactive tabs, label, title and fallback link.

## Verification contracts

The source fingerprint checker now also validates the recorded accepted candidate and history chain; the rendered check validates the built _static/rutherford-interactive.html bytes. The --integrated full-domain test exercises the actual active HTML for all 7,171 slider states with the same geometry, label and marker-clearance checks as the approved candidate. The previous 3 candidate test modes remain. The integrated browser gate retains the original native-tab, iframe-height, local link, keyboard/reset and responsive checks and extends actual standalone and embedded contexts with the shared candidate geometry/typography/lineweight assertions and limiting-case controls. Existing reading-time, physics, figure, Manim, Colab, strict execution and responsive gates remain required. No deployment or consolidation.
