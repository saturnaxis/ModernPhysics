# v1.2.06.02 — Authorized Visual Corrections

## Scope and preservation

Reconstructed v1.2.06.01 from the original project and incremental archives; its 35 preservation hashes passed before editing. Author authorized Thomson schematic, hydrogen emission/absorption, zinc stopping potential, and numerical source-only bremsstrahlung correction. All other 32 existing protected files retain their hashes (including 11 MP4s, 11 posters, and original Manim notebook). The registry updates exactly three existing hashes and adds four source fingerprints. Three markdown cells (zero-based 1, 12, 22) changed only the obsolete figure caveats; all other cells, IDs, tabs, code, stored outputs and instructional content unchanged.

## Static figures

- Thomson: reproducible dimensionless Lorentz equation for rightward electron, downward electric field and into-page magnetic field. Upward net force in field region; outgoing line tangent continuous at plate end. Solid undeflected reference and dashed deflected beam; uniform field confined to shaded region, plate signs and field arrows. New schematic drawn with Matplotlib rather than altering original raster; numerical scale illustrative.
- Hydrogen: exact plotted centers 410.2, 434.0, 486.1, 656.3 nm (conventional approximate air wavelengths), shared linear wavelength coordinate for both strips and both graphs, peaks and dips aligned; Gaussian broadening and relative strengths/colors illustrative, not measured.
- Zinc: recovered original notebook cell 27 in a standalone script; use exact h/e and c, correct intercept -4.3 V and label threshold with units, preserve original layout and analytical illustrative markers. Extrapolated negative values are not measurable stopping potentials.

All three PNGs visually inspected after regeneration; no hosted rendering or manual author acceptance claimed. Font and curve styles follow design principles. Original artwork for other figures untouched.

## Bremsstrahlung

Original notebook preserved. Separate candidate scene calls pure SciPy model. Scaled x,y by 1e-11 m, p by m_e*c, t by 1e-18 s, DOP853 adaptive solver, dense output. Closest approach is positive-direction root of r·p=0. Emission is set at closest approach + 2e-20 s, interpreting the original 20 steps at nominal 1e-21 s as a fixed time delay. This is a modeling choice, not measured emission timing. Exit root x=6e-11 m. Preserve softened Coulomb potential, fixed tungsten nucleus, 35 keV incoming and 23 keV outgoing total mechanical energy, 12 keV prescribed loss with unchanged momentum direction. The model does not enforce photon/nuclear recoil momentum conservation; no claim of a predictive quantum scattering spectrum. Sample each leg on a common normalized time grid for convergence and rendering.

Four numerical resolutions (coarse through reference), run with SciPy locally. Default vs reference path discrepancy approximately 1.45e-25 m, energy errors below 2e-13 keV on both legs, exit direction -23.6177562 degrees; closest approach 5.4830048943e-19 s. Energy jump 12 keV, event delay, continuity, exit and decreasing trajectory error verified. The reference is a finer numerical result, not an analytic ground truth. Candidate scene compiles but was not rendered; published video/poster are unchanged and continue to represent original source.

## Checks

17 active pages source check; 39 fingerprint checks; release notes 6, rendered JS policy 2, cleanup 4 unit tests; all four JS physics regressions; three static numerical models; four-level bremsstrahlung convergence. Added the two numerical scripts to existing CI without adding Manim render dependencies or weakening any gate. Jupyter Book and Manim not installed locally; full local render and rendered browser acceptance not run. No deployment or consolidation. Next: author reviews the three actual PNGs, successful hosted build and browser diagnostics; explicit authorization before any new video/poster replacement.
