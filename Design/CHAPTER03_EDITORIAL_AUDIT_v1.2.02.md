# Chapter 3 editorial and scientific audit — v1.2.02
**Summary:** Correct Chapter 3 instructional content and standardize worked examples.

Baseline: exact v1.2.01 changed-files ZIP over the original repository snapshot.
One-based original cell numbers remain valid (50 cells). The Chapter 2 example
format and Preamble/HW_template writing expectations were read directly from the
supplied notebook sources. All 11 original prompt strings remain unchanged, now
in a bold blockquote within a named etamu-exercise with a collapsed etamu-dropdown.
Solutions use Introduction, Methodology, Results and Discussion, and Conclusion;
they develop the symbolic model before numerical work and explain the result.
The homework cell remains untouched for v1.2.03.

## Cell-specific change record
| One-based cell | Applied correction / revision |
|---|---|
| 2 | Typographical and grammar corrections (TED-Ed, J. J. Thomson, Nobel Prize in Physics); Hertz's null electric deflection made consistent with the following discussion. Distinguish positive field magnitudes and negative electron q/m; revise example using balanced fields, nonrelativistic assumption and signed result. |
| 4 | Print charge-to-mass magnitude explicitly; regenerate stream output. |
| 5 | Hydrogen ion rather than neutral hydrogen atom in charge-to-mass comparison. |
| 6 | Distinguish charge magnitude of a drop from elementary charge, use absolute voltage magnitude, clarify oil-drop mass and wording. |
| 8 | Clarify that only 30 rows are supplied and the full-data fit is not locally reproducible; disclose heuristic integer assignment and magnitude fit. Match measurement 20 voltage sign to the CSV (+140.8 V). Preserve raw data and existing plot. |
| 11 | Correct contrast conjunction and compound adjective. |
| 13 | Correct 365.56 to 364.56 in reciprocal Balmer formula, Paschen denominator and monotonic/limiting argument; convert example while retaining all line values. Minor grammar edits. |
| 15 | Clarify fractional quark charges and discrete isotope masses versus average atomic weights. |
| 16 | Clarify thermal equilibrium; restore missing equality in integrated radiation, remove stray alignment marker and distinguish emissivity range; restructure furnace example. |
| 19 | Complete daily-energy part using Earth's projected disk, flux and one day; retain guard digits. Clarify Wien temperature inference and incident versus absorbed energy. |
| 20 | Compute daily intercepted solar energy, update numerical output. |
| 21 | Correct missing verb and tense; replace fixed wavelength long-wave criterion with dimensionless Rayleigh–Jeans limit; derive Planck derivative with correct sign and denominator, exclude nonfinite root, explain maximum. |
| 23 | Clarify work function and fixed-frequency intensity dependence, correct basic grammar. |
| 25–26 | Explicit classical surface-layer model, symbolic timescale and physical conclusion; molar mass terminology, spelling of intensity in code. |
| 28 | Photon flux and possible photocurrent dependence on frequency at constant irradiance; distinguish voltage and energy intercepts. |
| 30 | Clarify energy of individual photons and monochromatic beam. |
| 31 | Correct photon-energy substitution, include wavelength unit, distinguish stopping-potential magnitude and signed collector voltage. |
| 33 | Clarify energy balance and frequency/wavelength comparison. |
| 35 | Clarify quantum bremsstrahlung, initial energy notation, approximate recoil-neglect energy balance. |
| 37 | Distinguish voltage and kinetic energy, correct conversion to 0.0354 nm, retain Ulrey reference and comparison. |
| 41 | Describe classical Thomson reradiation with correct grammar. |
| 43 | Correct photon momentum fraction, electron momentum table row headings, energy-conservation wording and scope of observable Compton effect. |
| 44–45 | Correct Compton energy/wavelength calculation (Planck constant, missing addition), qualify binding-energy argument, use guard digits and forward recoil; print scattered-energy identification and angle. |
| 46 | Distinguish photon energy from kinetic energy and clarify single-photon recoil requirement. |
| 47 | Preserve referenced equation labels in explicit MyST math blocks; use correct c^4 rest-energy term, transverse momentum signs and strict inequality to prove impossibility of isolated single-photon pair creation. |
| 48 | Approximate heavy-nucleus threshold versus finite recoil; clarify positronium as bound quantum system, spin-dependent lifetime, two-photon assumption and neglect of binding energy. |
| 50 | Deliberately unchanged: assignment organization deferred to v1.2.03. |

## Verification
- Source structure: 50 cells; 11 original problem statements exact; 11 named
  exercise admonitions, 11 collapsed worked-solution dropdowns; four labeled
  writing sections per example; no legacy exercise directives; balanced MyST
  fences checked (longer outer fences for nested proof math blocks).
- Exact comparison to supplied v1.2.01: 20 figure-md/glue:figure blocks unchanged,
  including captions, labels, settings, alt text. All historical and other URL
  references retained. All unchanged code cells, metadata, and stored graphical
  output remained byte-for-byte identical in notebook JSON. Cell 50 unchanged.
  No external figure/assets, data, video or poster files modified.
- All 22 Chapter 3 Python cells executed in an isolated directory using local
  CSV and Matplotlib Agg; MyST glue mocked (book not rendered). Four numerical
  code cells' source/stream outputs updated (4, 20, 26, 45); all other code
  and saved outputs preserved. Ulrey standalone generated plot written only in
  temporary directory.
- Numerics: Thomson 1.36e7 m/s, |q/m| 1.79e11 C/kg; visible Balmer
  wavelengths 656.47, 486.27, 434.17, 410.29 nm; furnace 1547 nm;
  solar flux 1383.5 W/m², intercepted 1.53e22 J/day; Wien root 4.965,
  displacement 2.898e-3 m K; sodium 14.7 yr; lithium 0.17 V,
  209 nm; x-ray cutoff 0.0354 nm; Compton 0.05485 nm and 2.19 keV;
  pair-production proof checked algebraically.
- Millikan 30-row fit unchanged: 1.77393e-19 C, 10.7% error.
  Integer assignment and the histogram were not redesigned because graphical
  changes are deferred. Historical fit to 100 measurements cannot be verified
  with the supplied data.
- No hosted deployment, GitHub release, tag or agentic handoff. The existing
  v1.2.01 workflow remains unchanged; Jupyter Book and nbformat are absent
  locally, so actual MyST/Sphinx rendering, visual review and deployment
  remain pending. This is not an exhaustive historical-source fact check.
