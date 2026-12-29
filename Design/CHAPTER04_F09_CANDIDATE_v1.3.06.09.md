# F09 — Moseley experimental graph candidate

Status: awaiting author acceptance; no published notebook or artwork changed.

## Source and scientific method

H. G. J. Moseley, “The High-Frequency Spectra of the Elements. Part II,” Philosophical Magazine, series 6, vol. 27 (1914), pp. 703–713. [MIT-hosted scan](https://web.mit.edu/8.13/www/pdf_files/moseley-1913-high-freq-spectra-elements-part2.pdf), Table I p. 708, Table II p. 710, original graph p. 709, discussion p. 711. The file name contains 1913 but Part II is 1914. Inspected page images directly.

tools/data/moseley_1914.csv transcribes all 45 element/series rows in Tables I–II, their tabulated alpha, beta, phi and gamma wavelengths as printed (angstroms: the printed scale is wavelength times 10^8 in cm). The parentheses around Pr L-alpha (2.471) indicate the anticipated position, not an isolated measurement; the p. 710 discussion confirms the overlap with La beta. Retain that value in CSV marked estimated, omit from measured plot. Empty cells remain empty. All 92 available observed values plotted: K-alpha 21, K-beta 13, L-alpha 23, L-beta 19, L-phi 6, L-gamma 10. Historical line notation retained; no multiplet reinterpretation or synthetic observations. No error bars supplied because the tables do not give individual uncertainties.

Convert each wavelength to f = c / (lambda_A * 10^-10 m) then plot sqrt(f)/10^8 Hz^(1/2) horizontally and Z vertically, matching the historical orientation and original OpenStax instructional figure. The dashed guides are the approximate alpha relations, not regressions or additional observations: f_K = (3/4)cR(Z-1)^2; f_L = (5/36)cR(Z-7.4)^2. Use exact SI c and R = 10973731.568157 m^-1 as modern conversion/reference constants, without recalibrating historical wavelengths. Guide ranges bounded to observed Z. K alpha deviations for heavier elements and L alpha deviations remain visible. No data points added at the missing atomic numbers. The secondary line markers may lie very close in the original coordinates; do not shift them artificially.

## Proposed presentation

One static original SVG, 11.5 × 6 in intrinsic canvas (2070 × 1080 PNG preview); 16-point base and math labels, 14-point axis ticks and endpoint element labels, compact shape-coded legend and explanation to the right, restrained grids and bold axes. White figure canvas for stable dark/light contrast; no reliance on color alone. No tab set for one figure. Propose the established intrinsic-fit class with width up to the content box, aspect ratio maintained, no forced stretching. At acceptance/integration, check realistic widths, 120% zoom, both themes, and mobile legibility. Candidate generator enforces text containment; close spectral markers are not displaced. Browser integration is not yet verified.

Proposed alt: Historical Moseley plot of atomic number against square root of X-ray frequency; 92 observations across six K and L spectral lines, with dashed approximate K-alpha and L-alpha relations.

Proposed caption: Moseley's measured characteristic X-ray wavelengths, converted to square root of frequency, show the nearly linear relationship with atomic number. Markers are historical measurements; dashed curves represent the approximate K-alpha and L-alpha relations. Figure credit: original ModernPhysics artwork using data from [Moseley (1914), Tables I–II](https://web.mit.edu/8.13/www/pdf_files/moseley-1913-high-freq-spectra-elements-part2.pdf); original illustration reference: [OpenStax: University Physics Vol 3](https://openstax.org/books/university-physics-volume-3/pages/8-5-atomic-spectra-and-x-rays).

Original figure label moseley-experiment-fig, caption and all surrounding prose remain untouched pending approval.

## Reproduction and acceptance

Run python tools/generate_moseley_graph.py; then python tools/test_moseley_graph.py. Fresh-process deterministic checks compare two runs in the same runtime; stored assets protected separately by exact candidate SHA-256. No cross-environment byte equality required. Candidate generated locally with Matplotlib 3.10.8, NumPy 2.3.5 and Pillow 13.0.0. Reproduction test enforces maintained Pillow floor, not absence of the remaining advisory.

Author checklist:
- [ ] Historical data completeness and conversions; treatment of unmeasured Pr L-alpha.
- [ ] Graph axes, approximate alpha laws and experimental/theoretical distinction.
- [ ] Typography, marker distinction, graphical proportions and right-hand annotations.
- [ ] Proposed single-figure responsive presentation, alt, source attribution and caption.

If accepted, promote the exact accepted SVG without regeneration; preserve original figure ID, numbering and cross-references; add source/rendered/browser protection. No deployment or automatic handoff.
