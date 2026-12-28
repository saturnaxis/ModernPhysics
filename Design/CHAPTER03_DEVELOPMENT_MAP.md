# PHYS 321 Modern Physics — Chapter 3 development map

**Baseline:** supplied `ModernPhysics-main.zip`, GitHub snapshot
`09b81068b6cfe47a035bce1bfeec5693413bc425` (2026-12-27).
**Target:** Chapter 3, *Experimental Quantum Physics*.
**Working release:** v1.3.00 (Chapter 3 accepted and consolidated locally; milestone deployment not initiated).
**Chapter milestone:** v1.3.00 — author authorization and hosted candidate acceptance complete; milestone tag/release remains contingent on a new successful main-branch workflow.

## 1. Baseline and scope

Chapter 2 is the direct style reference, not a request to rework that chapter.
The original Chapter 3 notebook had 50 cells, 11 legacy orange worked exercises, 11
homework prompts, no separate In-Class Exercises section, and 11 embedded Manim
videos. Preserve its existing section sequence and historical papers. Chapter 9
and 12 are one-cell placeholders; completing them is a separate course-level
priority, not part of this Chapter 3 release. The book remains a junior-level
physics course with a strong experimental and computational emphasis.

One-based cell positions below refer to the original snapshot, not positions
after insertions. Use heading and equation/figure labels as more stable anchors.

| Section / cells | Existing material | Targeted work |
|---|---|---|
| Discovery of the X-Ray and Electron (2–5) | CRT realistic/schematic/video tabs; Thomson exercise and calculation | Rewrite worked example; check signs, velocity selection, and deflection assumptions; optional compact crossed-fields demo |
| Determination of Electron Charge (6–10) | Oil-drop infographic, external video, charge data animation, CSV, histogram and fit | Fix local data dependency (in v1.2.01); audit inferential model and units; preserve data/plots pending visual review; candidate charge quantization activity |
| Line Spectra (11–14) | Spectrometer/Doppler animations, hydrogen comparison, spectral-line exercise | Hydrogen series/wavelength interactive; check Rydberg limits and visible range; preserve historical Balmer context |
| Quantization (15) | Harmonic/overtone figure | Check attribution and legibility; replace only if a real deficiency; avoid unnecessary animation |
| Blackbody Radiation (16–22) | Cavity and spectrum animations, classical comparison, three worked exercises | Reuse existing Chapter 1 blackbody JS where appropriate; temperature/peak and classical-vs-Planck comparison; validate units and limits |
| Photoelectric Effect (23–34) | Manim, stopping-potential figure, experimental plot and three examples | Frequency/work function/intensity and stopping-potential interactive; audit experimental and classical assumptions |
| X-Ray Production (35–40) | Bremsstrahlung animation, Duane–Hunt example and historical Ulrey plot | Validate cutoff and historical data; candidate voltage/cutoff demo only if time and instructional value warrant it |
| Compton Effect (41–45) | Manim, two-panel figure, worked example and code | Angle versus wavelength shift interactive; verify kinematics and electron-binding qualification |
| Pair Production and Annihilation (46–49) | Two Manim videos, free-space conservation proof and nucleus recoil | Check momentum conservation, threshold and terminology; no new animation presumed |
| Homework (50) | 11 existing questions, unformatted prose | Preserve source questions, restructure In-Class and Homework, style per Chapter 2, audit solvability and scope |

## 2. Release sequence

| Release | Deliverable and acceptance gate |
|---|---|
| **v1.2.01** | Infrastructure and inventory: source/HTML validation, deployment workflow, VERSION and changelog, local-first Millikan data reader. First hosted build and visual comparison required before removing tracked docs. No instructional rewrite. |
| **v1.2.02** | Implemented locally; hosted validation pending. Editorial + worked-example conversion: audit spelling and grammar throughout Chapter 3; log cell/heading and proposed replacement; retain voice. Convert all 11 examples to Chapter 2's `etamu-exercise` and collapsed `etamu-dropdown` solution template. Check every formula, numerical result, unit, calculation and equation reference. Keep original exercise blocks with `remove-cell` only if useful for traceability; don't render duplicates. Correct significant scientific issues explicitly in the log. |
| **v1.2.03** | Implemented locally; hosted validation pending. Separate In-Class Exercises (three meetings: crossed fields, silver photoelectric effect, Compton scattering) and Homework Problems (eight remaining prompts). All 11 source questions retained exactly once, with original numerical data; clarified ambiguous models. Chapter 2 format and correct Chpt03 filenames. See the assignment audit for original-to-new numbering and integrated verification. No published solutions. |
| **v1.2.03.01** | Implemented locally; hosted validation pending. Refine all 11 worked solutions into student-level scientific narrative, retaining the four Chapter 2 writing headings, original questions, displayed equations, numerical content and scientific references; establish permanent narrative exposition principle. Assignments and all non-solution content preserved. |
| **v1.2.04** | Implemented locally; hosted validation pending. Reuse unmodified Glidepath blackbody v1.3 Sandbox in spectrum animation tab-set, link classical cavity-mode comparison; add photoelectric stopping-potential figure/interactive tab-set with explicit current-model assumptions, keyboard controls, reset and themes. Physics and source checks passed; hosted browser smoke gate added. See v1.2.04 interactive audit. |
| **v1.2.05** | Implemented locally; hosted validation pending. Hydrogen series and Compton kinematics, paired with original figures; no optional demos added. Physics checks passed; see v1.2.05 interactive audit. |
| **v1.2.05.01** | Correct iframe-associated tab detection after hosted run 141008476195 failed; retain browser diagnostics and test both viewports. Hosted acceptance pending. |
| **v1.2.05.02** | Failed hosted rendered validation; superseded. |
| **v1.2.05.03** | Disable Thebe and Binder; hosted run 141037035697 still detected residual Thebe scripts on all 17 pages. |
| **v1.2.05.04** | Allowlisted post-build removal of obsolete Thebe scripts; retain diagnostics and strict validation. Actual earlier captures passed targeted cleanup; current hosted build rejected fallback kernel configuration. |
| **v1.2.05.05** | Recognize confirmed default Binder kernel config and root directory form; both current hosted captures pass cleanup, exact preservation and idempotence. Hosted accepted, run 141057225129; 17 active pages, zero errors. |
| **v1.2.06** | Figure and Manim audit plus necessary corrections: review all 8 existing figure-md entries, 11 animation entries, Ulrey glue figure and inline plotted outputs for attribution, legibility, numerical validity and accessibility. Capture source scripts for new renders; locate existing original Manim scripts outside repo if available. Replace only problematic figures, and never regenerate author-approved visuals just to standardize styling. Preserve labels, captions and layout where already accepted. |
| **v1.2.06.01** | Integrate original Manim notebook, source audit and offline extraction; preserve media. |
| **v1.2.06.02** | Three authorized static figures regenerated; bremsstrahlung source candidate corrected and numerically verified, original video retained. See CHAPTER03_VISUAL_CORRECTIONS_v1.2.06.02.md. |
| **v1.2.06.03** | Final visual and hosted acceptance; resolve outstanding render/provenance issues. |
| **v1.2.06.05** | Final author approval and hosted candidate acceptance recorded; no separate deployed version. |
| **v1.3.00** | Consolidated locally with author approval; source and cumulative archives prepared. Existing workflow must pass on the exact milestone commit before creating its tag/release. |

**Current disposition:** v1.2.06.04.06 passed the hosted candidate run, v1.2.06.05 records author and hosted acceptance, and v1.3.00 is consolidated locally. The table retains intermediate status at each historical release; superseded pending checks are closed by the accepted candidate. The final candidate contains 51 cells, 22 executable Python cells, 11 worked examples, three in-class exercises, eight homework problems, four interactives and 11 videos/posters. Optional crossed-fields, charge-quantization and X-ray cutoff activities are deferred, not milestone blockers.

**Next:** author-controlled application of the milestone and normal CI verification of the exact v1.3.00 commit; then start a separate Chapter 4 inventory/roadmap when requested. Preserve the accepted Chapter 3 baseline.

The sequence can be consolidated further if changes are independently testable
and reviewable together. A failure requiring a correction may use a patch
(e.g. v1.2.04.01). Do not version mere audit reruns or a successful hosted check.

### Worked examples

Convert legacy examples at original cells **2, 13, 16, 19, 21, 25, 31, 33, 37,
44, 47**. Chapter 2 cells 13 and 61–62 are the style references. Use named example
heading and bold prompt in a blockquote. The dropdown solution uses **Introduction,
Methodology, Results and Discussion, Conclusion** with symbolic development before
numeric substitution, appropriate units and a physical check. Keep supporting Python
near the example and verify the values; don't bury student-facing computational
reasoning in hidden glue cells.

Initial audit flags (not an exhaustive correctness review):
- Original cell 37 gives 35 kV acceleration, but incorrectly states acceleration
  voltage as 35 keV, and converts 3.5e-11 m to 0.35 nm rather than 0.035 nm.
- Cell 44 writes the Planck constant with exponent -23 instead of -34 in the
  substitution line. Verify the stated result and the recoil angle.
- Cell 13 treats 400–700 nm as visible while asking for the four conventional
  visible Balmer lines, including H-delta near 410 nm (consistent); ensure series
  limits and monotonic reasoning are clear.
- Cell 48: distinguish the approximate 1.022 MeV pair threshold near a massive
  nucleus from the exact recoil-corrected threshold in homework 10; avoid
  contradictory equal/greater-than language. Verify positronium lifetime wording
  against the physical state, not a single universal lifetime.
- Cell 10: review assignment of integer charge bins and fit assumptions; preserve
  raw data. The committed CSV contains 30 rows (not 100); the prose says the table shows the first 30 of 100 measurements. Clarify exactly which data are analyzed and locate the full data only if the author has it. Cell 9 axis says "balls"; verify terminology.

### Interactive behavior specifications

| Interactive | Controls | Outcomes / regression checks |
|---|---|---|
| Blackbody (reuse) | Temperature; classical comparison if present | Peak shifts to shorter wavelength with increasing T; integrated flux follows T^4; distinguish spectral radiance/exitance |
| Photoelectric | Frequency or wavelength, material work function, intensity, retarding potential (if helpful) | Below threshold no emission; above threshold Kmax = hf − phi; stopping voltage = Kmax/e; intensity changes current, not Kmax |
| Hydrogen | Lower/upper levels or series selection, finite transition limits | Upper level > lower level; correct UV/visible/IR region and series limit; clear wavelength units |
| Compton | Incident wavelength or energy, scattering angle 0–180° | Shift ranges from 0 to 2h/(m_ec); preserve energy/momentum, max energy transfer at backscatter, show numerical wavelength |
| Optional crossed fields | E, B and electron speed/direction | No deflection at v=E/B for perpendicular fields; show force directions and model assumptions |
| Optional X-ray cutoff | Tube potential | lambda_min=hc/(eV), decreasing as voltage rises |

## 3. Existing visual assets and Manim inventory

All video files and posters are in `_static/videos/` and `_static/images/`,
with matching stem `<stem>.mp4` and `<stem>_final.png` (including the two pair videos).

| Stem | Section |
|---|---|
| ThomsonCRT | Discovery |
| MillikanChargeData | Electron charge |
| SpectrometerMeasurement | Line spectra |
| SpectralDopplerShift | Line spectra |
| BlackbodyCavity | Blackbody |
| BlackbodySpectrum | Blackbody |
| PhotoelectricEffect | Photoelectric |
| XRayBremsstrahlung | X-rays |
| ComptonScattering | Compton |
| PairProduction | Pair production |
| PairAnnihilation | Pair annihilation |

The original snapshot lacked scene source. The author supplied the original notebook in v1.2.06.01; retain it in `Manim/` with offline extraction and render instructions. All eleven scene definitions are present. Render equivalence remains unverified. Normal CI does not install or run Manim.

## 4. Testing and automation

- Source checker checks the active TOC, notebook structure, stored errors, version
  and changelog, explicit local raw media and pair assets.
- A clean force-executed Jupyter Book 1 build uses Python 3.11 and a PHYS 2425-aligned
  dependency set. Permit no execution errors; investigate build warnings rather
  than silently ignoring missing content. As existing warnings get resolved,
  introduce a warning allowlist or strict mode; the first candidate uses normal
  Sphinx warning handling and separate rendered checks.
- Verify all 17 active pages, index and local HTML media; check expected embedded
  videos. Retain build log and JSON diagnostics. This is not yet an exhaustive
  cross-reference or browser regression test.
- Future implementation releases should add numerical reference tests for each new
  JS model; source/caption link checks; accepted figure source/output fingerprints;
  and optional browser smoke suite for tabs/dropdowns and responsive themes.
- Hosted author check: Chapter 1 and 2 unchanged in instructional content; check
  /home.html, Colab launch, Chapter 2 work-solution dropdowns, Chapter 3 media
  (11 videos, posters, figures), Python outputs, math, tabs/captions, and later
  chapter navigation. Check small screen and dark/light modes. Archive baseline
  screenshots if useful. Acceptance is recorded without a separate version bump.
- Do not use Manim, JS generation or redesign of protected artwork in deployment.
- Use Instant by default; ask explicit permission before an agentic handoff.
  Supply changed-files ZIPs for development releases and full source at milestones.

### v1.2.05.02 — Thebe Initialization Hotfix

Run 141013084313 passed tab activation but failed on duplicate THEBE_JS_URL declarations. Apply page-context registration deduplication and rendered integrity checks. Hosted build and browser acceptance, including notebook launch controls, are required before v1.2.06.

### v1.2.06.03 — Hybrid Visual Corrections and Bremsstrahlung Rendering

Author approved final bremsstrahlung poster and authorized media replacement subject to technical checks. Integrate supplied render, final single-cell source and original provenance; all three corrected static figures subsequently received explicit author visual approval. Next: v1.2.06.04 final hosted and visual acceptance, then v1.3.00 milestone.

### v1.2.06.04 — Visualization-First Responsive Interactives

Compact responsive activity layouts; author and hosted verification pending. Next v1.2.06.05 final acceptance, then v1.3.00 milestone.

### v1.2.06.04.01 — Zoom-Stable Interactive Layouts
Correct premature stacked layout and iframe sizing. Verify real browser zoom and embedded widths before v1.2.06.05 acceptance.

### v1.2.06.04.02 — Blackbody Responsive Layout Hotfix

Address hosted run 141106829326 mobile Sandbox and iframe failures. Require successful independent 96-case zoom suite and embedded tab checks before v1.2.06.05; retain accepted media and all scientific gates.

### v1.2.06.04.03 — Scientific Display Alignment and Figure Presentation
Align interactive controls with scientific displays and separate Compton apparatus and spectra into full-width tabs. Hosted build, native caption numbering, 96 zoom cases and author visual acceptance remain required before v1.2.06.05.

### v1.2.06.04.04 — Blackbody Display Alignment Hotfix
Correct the ten hosted blackbody alignment failures and tablet toolbar clipping. Require all 96 hosted zoom cases and rendered tabs to pass before v1.2.06.05.


### v1.2.06.04.05 — Blackbody Independent Spectrum Layout Hotfix

Hosted run 141133224366 (v1.2.06.04.04) completed 96 zoom cases with 86 passes and ten Blackbody failures (desktop/tablet 80–120%). The document-wide `aside` selector matched the hidden Walkthrough panel; all ten captured HTML files confirm this. Correct the test scope and retain the actual three-pixel tolerance, independently align compact controls with the intrinsic-height spectrum, and verify no downward displacement when opening advanced settings. Retain all 96 direct zoom cases and run an additional 24 manual Sandbox activations. Preserve the earlier accepted visual/media fingerprints and Colab-only architecture. Local model/preservation and layout-contract tests pass; local Chromium unavailable. Require a new hosted all-green build and author desktop/tablet/phone visual review before v1.2.06.05 final acceptance and the v1.3.00 milestone. See CHAPTER03_BLACKBODY_INDEPENDENT_LAYOUT_AUDIT_v1.2.06.04.05.md.


### v1.2.06.04.06 — Compton Figure Aspect-Ratio Hotfix
Author reported stretched Apparatus and Data panels. Hosted HTML contains an inline width: 100% from the MyST image directive while custom.css imposes max-height: 60vh. Replace forced sizing with opt-in intrinsic-ratio fit, centered in each tab; preserve both PNGs and all other visual and instructional assets. Test actual rendered natural/rendered aspect ratio and panel bounds in existing three-viewport rendered-tab checks. Hosted acceptance remains required before v1.2.06.05 and the v1.3.00 milestone.


### v1.2.06.05 — Final Chapter 3 Acceptance Review

Hosted run 141153919899 passed all 120 independent viewport-contraction cases, rendered-tab and figure-fit tests, Colab launch and source download checks, 17 active source/rendered pages, 47 protected fingerprints, JavaScript physics, Manim source and numerical tests, and deployment. The author explicitly approved all seven final visual criteria and authorized consolidation. This is the acceptance record for the v1.2.06.04.06 deployed candidate, not a separate hosted build.

### v1.3.00 — Experimental Quantum Physics — Chapter 3 Milestone

Consolidated original snapshot plus all prior implementation patches, including recovered cleanup scripts, test fixtures, Manim dependencies and extraction instructions. Retain 47 original fingerprints and protect the four accepted interactive sources (51 entries). All instructional, visual, media, configuration, design principle and workflow content remains unchanged relative to the reconstructed accepted candidate; only milestone metadata/records and the registry are updated. Archive excludes generated docs and the duplicate CSV cache per the existing cleanup plan. See CHAPTER03_MILESTONE_ACCEPTANCE_v1.3.00.md for scope, hosted evidence, author acceptance and local verification. No deployment or agentic handoff initiated.
