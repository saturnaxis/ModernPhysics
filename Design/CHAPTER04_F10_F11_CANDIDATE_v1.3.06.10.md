# F10 and F11 — Franck–Hertz apparatus and historical experimental graph

Status: candidate only, pending author acceptance. Baseline v1.3.06.09.02 (hosted acceptance evidence for that version not supplied). No figure integration.

## Read-only audit of the published artwork

- F10, `Franck-Hertz-fig`: [modern instructional tube photograph](https://commons.wikimedia.org/wiki/File:FranckHertzHgTube.jpg), E. A. Schiff, CC BY-SA 3.0. Useful real-world context, but remote URL brittle; photograph alone does not show potential differences or energy loss. The original 1914 apparatus had cylindrical electrodes, a heated platinum wire D, platinum-wire mesh N and collector foil G (primary paper p. 459, Fig. 1). The proposed drawing is a modern planar *teaching schematic*, not a reconstruction of the historical tube. C/G/A correspond to the current chapter terminology, not D/N/G. Retain the original photo and credit as historical context/reference; optional complementary native tabs only if separately approved and a licensed local copy obtained. No photo downloaded or altered.
- F11, `FH-voltage-fig`: [Wikimedia redraw](https://commons.wikimedia.org/wiki/File:Franck-Hertz_en.svg), Ahellwig (2006), public domain. Smooth curve omits the original measurement markers; remote asset is brittle. Replace, pending approval, with a locally generated original plot from the primary source.
- Primary source: J. Franck and G. Hertz, “Über Zusammenstöße zwischen Elektronen und Molekülen des Quecksilberdampfes und die Ionisierungsspannung desselben,” Verhandlungen der Deutschen Physikalischen Gesellschaft **16**, 457–467 (1914). Author-supplied scan stored byte-for-byte at `_static/references/Franck-Hertz-Experiment-VH1914.pdf`. Existing Figure 4.11 caption now links the visually unchanged words “1914 paper by Franck and Hertz” to the local copy, as explicitly requested. No other notebook edit. The paper predates the modern excitation interpretation; its ionization language is historical, not endorsed as current science.

## F10 candidate

Original Matplotlib schematic shows thermionic emission, Hg vapor, grid, collector, current meter, accelerating and retarding voltage connections with correct polarity, and separate representative collected/rejected electron paths. Approximately 4.9 eV excitation loss and approximately 1.5 V retarding potential follow the intended teaching context, not a claim about exact original apparatus settings. No-excitation path is illustrative; elastic scattering and thermal/contact-potential effects not modeled. Arrow ending before collector denotes insufficient longitudinal energy after loss. Not drawn to scale.

Proposed caption: An accelerating voltage drives thermionically emitted electrons through mercury vapor toward the grid. Electrons losing energy by excitation may not overcome the retarding potential to reach the collector. Original ModernPhysics schematic; apparatus context: Franck and Hertz (1914), Fig. 1; existing instructional photograph by E. A. Schiff (Wikimedia Commons, CC BY-SA 3.0).

Proposed alt: Schematic tube with heated cathode, mercury atoms, grid and collector, applied voltage polarity, one collected electron path and one arrested following an excitation.

## F11 candidate — source and digitization

Primary PDF p. 6 (printed p. 462), Fig. 3, Kurve 3. Render with `pdftoppm -f 6 -l 6 -r 145 -png PDF prefix`; crop the resulting 1199×1561 PNG to 620×720 at +390+365. Centers of 29 visible open measurement markers read manually from the crop, stored as integer pixels in `tools/data/franck_hertz_curve3_pixels.csv`. Calibrate x=5 to 0 V and x=613 to 15 V; y=710 to 0 and y=9 to 350 original graph units. Slight scan skew and manual reading limit precision; approximate digitization precision ~0.1 V and ~5 plotted current units, **not** reported measurement uncertainties. Current units are not labeled in the historical figure, so use arbitrary units. No extrapolated points, model curve, or fabricated measurements; line segments guide the eye. Sampled maxima are not necessarily the original drawn curve extrema; p. 463 reports 4.8–5.0 V separation, interpreted historically as ionization, with 4.9 V adopted. The arrow spans the first two observed maxima and labels the published approximate spacing, not an exact fit. Modern interpretation: discrete Hg excitation.

Proposed caption: Approximate digitization of the measurement markers in Franck and Hertz (1914), Fig. 3, p. 462. Repeated current maxima are separated by about 4.9 V; segments guide the eye. Original ModernPhysics plotting; primary paper locally linked, prior redrawing by Ahellwig credited as historical presentation reference.

Proposed alt: Collector current versus accelerating voltage from zero to 15 volts, with 29 approximate digitized historical markers rising and falling in three peaks; the annotated separation is about 4.9 volts.

## Presentation and reproducibility

Both 11.5 × 6 inch landscape SVG/PNG candidates; 16 pt body/math, 14 pt ticks and subordinate notes; original assets, compact right annotations, open vector arrowheads, subdued grid and explicit arbitrary units. Native single figures with existing labels and custom-wide-figure sizing proposed; verify centered intrinsic ratio, mobile and 120% zoom on integration. Candidate PNG 2070×1080; no published artwork changed. Reproduce with `python tools/generate_franck_hertz.py --out <directory>`. Same-environment fresh runs compared exactly; separately preserve candidate source SHA and dimensions across environments. No untrusted image processing in the generator; PDF is a static reference, not parsed by CI. Existing security audit and outstanding alert remain unchanged.

## Author acceptance checklist

- F10 physical context, cathode/grid/collector, supply polarity and representative electron paths.
- F11 historical marker selection, calibrated axes, separation and distinction from schematic models.
- Typography, arrowheads, annotations, graphical balance and landscape proportions.
- Proposed single-figure presentation, accessibility, local original-paper reference and historical photograph attribution/retention approach.

No integration until explicit acceptance. Any changes to scientific exposition (e.g. the precise mercury excited-state identification or elastic recoil approximation) require separate author authorization.
