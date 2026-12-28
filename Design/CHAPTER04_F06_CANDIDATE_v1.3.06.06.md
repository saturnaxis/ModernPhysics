# F06 Bohr orbital and energy diagrams — v1.3.06.06

Date: 2026-12-28. Base: v1.3.06.05.02. Candidate-only release; author acceptance pending. The prior strict executed build and browser gates remain required and local environment limitations are not waived.

## Instructional scope and source

Existing figure hydrogen-energy-fig in cell 13 (one-based) uses hydrogen_energy_levels.gif and credits HyperPhysics (http://hyperphysics.phy-astr.gsu.edu/hbase/hyde.html). Retain that figure, credit, notebook and adjacent hydrogen-spectrum-fig (F07) unchanged until explicit authorization. The original artwork proposed here is generated independently with Matplotlib, attributed to ModernPhysics under repository license; retain HyperPhysics as the linked instructional reference. No external files or measured data were used. The historical Bohr picture is not a literal quantum-mechanical orbital.

Use the chapter's fixed-nucleus equations and notation, r_n = n² a_o, a_o = 0.053 nm (chapter 0.53 × 10⁻¹⁰ m), E_n = −E_o/n², E_o = 13.6 eV, and the original illustration's electron wavelength λ_n = 2π n a_o. The n = 1…5 states preserve its instructional scope; the wavelength relation satisfies n λ_n = 2π r_n. No new measured values or assumptions; no corrections to the existing derivation. The source chapter's existing issues remain separately subject to author approval.

## Proposed complementary panels

- Orbital radii: actual circles with normalized radii 1, 4, 9, 16 and 25 at common origin on an equal-aspect plane. One representative electron is on the n=3 allowed circle, radius dimension r_3 drawn from the nucleus. Colored point key clarifies two particles, not an electron per shell; particle marker sizes are schematic. All circles are complete. Historical-model and scale disclaimer retained in the graphic. The existing electron-wavelength relation remains visible.
- Energy levels: exact level geometry −13.6, −3.4, −13.6/9, −0.85 and −0.544 eV, respectively, with concise labels −13.6, −3.4, −1.51, −0.85, −0.54. Axis linear in eV; leader annotations are displaced, never energy lines. Zero-energy ionization limit and continuum region distinguished; ground-state ionization energy marked with a dimension arrow, not a radiative transition. Only first five discrete levels drawn; n→∞ identifies limiting threshold rather than an extra bound state.

Reproduction: run `python tools/generate_bohr_figures.py`. Matplotlib 3.10.8; SVG deterministic hash salt, date omitted; 180 dpi PNGs (orbital 1296 × 1224, energy 1296 × 1170). 16 pt base/math/axes, 14 pt ticks/footer, 2.5 pt model geometry, 2.2 pt open dimension arrows, 1.1–1.25 pt subordinate leaders. White background maintains intrinsic contrast across themes. Reviewed resized 650 and 500 px previews; actual desktop/mobile/light/dark/120% responsive embedding awaits integration. Proposed presentation: reuse existing native complementary figure tab-set (Orbital radii first, Energy levels second), preserving hydrogen-energy-fig native numbering and a single shared caption/credit. Fit intrinsic aspect ratio without stretching and review actual widths; mobile may require further author-approved layout refinement. Do not integrate either panel during this release.

Proposed caption: In the historical Bohr model, allowed orbital radii grow as n² while the bound-state energies approach zero as −1/n². The ground-state ionization energy is 13.6 eV. Figure credit: original ModernPhysics artwork; instructional reference HyperPhysics (retain existing linked reference).

Proposed alt (orbital): Five concentric Bohr model circles with radii proportional to n squared, a central nucleus and one electron on the third orbit; particle sizes are schematic.
Proposed alt (energy): Five hydrogen energy levels at their exact positions on a linear energy scale, with the ground state at −13.6 eV and zero-energy ionization threshold.

## Author review

1. Orbital radius scaling and historical model context, nucleus and representative electron.
2. Radius dimension, quantum numbers and wavelength formula.
3. Energy-level spacing, numerical labels, ground state and ionization threshold.
4. Typography, label clearance, proportions, and proposed complementary tab presentation and attribution.

Separate candidate registry protects reproducibility without refreshing accepted baselines. New tests check the chapter-rounded constants, radii, energy convergence, standing-wave identity, actual plotted circles and energy lines, annotation bounds/collision of energy labels, candidate hashes/PNG-SVG ratios and unintegrated source. Prior 80 checks remain unchanged. Author acceptance is required before promotion; no deployment.
