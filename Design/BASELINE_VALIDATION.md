# Current validation baseline — v1.3.05

## v1.3.05 figure/media audit

All eleven local workflow commands exited zero: source, Chapter 3 fingerprints, release notes, rendered JS fixtures, Thebe cleanup, interactive models, blackbody layout, code wrap, figure models, bremsstrahlung and active scene. Read-only source/asset inspection; remote DNS unavailable, Jupyter Book unavailable; hosted build/browser and prior wrap hotfix acceptance pending. No scientific, notebook, asset, workflow or test edits.


## v1.3.04 assignment organization (2026-12-28)

Author approved three in-class questions (original 1, 3, 6) and six homework
questions (original 2, 4, 5, 7, 8, 9). All nine question bodies match the
previous source after removing presentation markup and normalizing whitespace.
Notebook cells 0–23 are identical as JSON objects; only the assignment cell
was replaced with two sections. Existing science, code and outputs unchanged.
All eleven local workflow test commands passed: source (17 pages), preservation
(51 assets), release notes, rendered JS fixtures, Thebe cleanup fixtures,
interactive physics, blackbody layout, code wrap, figure models, bremsstrahlung
convergence and active Manim scene. No workflow or test changes. Jupyter Book
not installed locally; rendered and hosted browser checks remain pending,
including the v1.3.03.03 word-wrap hotfix rerun. No deployment.


## v1.3.03.03 scoped word-wrap browser regression hotfix (2026-12-28)

Evidence: user-supplied logs_141512944844.zip and book-validation(8).zip.
GitHub Actions run 141512944844, commit
fbd00f0f76d716032dcbe478f9951f2d06174ff8. The build job checked all 17
active source pages (zero errors) and 51 protected fingerprints, generated
the book HTML successfully, checked all 17 rendered pages (zero errors),
and passed the existing 96 direct + 24 manual responsive layout cases
(zero failures). The code-wrap fixture printed its first PASS for widths,
themes, keyboard, persistence, synchronized state and unchanged clipboard
input. It then timed out at line 82, a page-wide
wait_for_function("!document.querySelector('pre .etamu-break')").
The sample fixture contains two identical 94ch inputs. Only the first
was widened to 105ch; the second legitimately retained a break. The
document-wide predicate could not distinguish independent blocks. This
is the directly identifiable test-scoping error; no production wrap
failure is demonstrated by the supplied evidence. No wrap-specific
failure geometry/screenshot was retained on that run.

The corrective candidate uses per-block marker counts, tests that the
unchanged sibling retains its break, then reverses widths and tests the
opposite state. Existing validation is not disabled or weakened. Wrap
failure geometry/HTML/screenshots are now captured under browser-diagnostics/
and picked up by the existing artifact upload step. Production CSS/JS,
all notebooks, scientific content, workflow and configuration are unchanged.

Local: Python syntax and Node wrap tests passed; existing source,
preservation and regression checks passed. Chromium executable and
Jupyter Book are unavailable locally. A fresh hosted run must confirm
the two-block resize, real rendered Chapter 3/4 controls and all existing
gates. The failed build did not reach deployment; no deployment initiated
by this hotfix.

## v1.3.03.02 argument-aware Python word wrap (2026-12-28)

Port from the supplied IntroPhysics v1.2.10.06.04 cumulative archive.
The new width-measurement and separator selection match that release
with a pure helper for testing, exact-fit handling and ordinary CSS fallback
if measurement is unavailable. Preserve ModernPhysics's book-specific
preference and output exclusion. Empty markers inserted within highlighted
DOM text do not change source text. Width-dependent pseudo-elements and
an indent create visual-only continuations; the active icon uses a solid
blue background and white stroke in both themes.

Local: Node DOM and pure argument-selection checks pass, including the
donor sample's last two parameters, quoted/nested commas, exact fit,
narrower sizes and oversized fallback. Syntax checks and existing source/
preservation/regression checks pass. Existing hosted browser fixture now
requires exact active/inactive colors, sample continuation, unchanged
source/copy input and removal of stale breaks when resized. Chromium
binary and Jupyter Book/Sphinx unavailable locally, so actual rendered
geometry, clipboard and visual acceptance remain pending. No Python
notebooks, outputs, figures or other scientific content changed. No
deployment/consolidation.

## v1.3.03.01 Python code presentation and word wrap (2026-12-28)

The icon-only control is adapted from IntroPhysics v1.2.10.06.03. Code
wrapping is enabled by default, toggled across all eligible inputs,
persisted per ModernPhysics book, and not applied to outputs. Only CSS
presentation changes; no notebooks, scientific content, copied text or
physical source lines are changed. The existing copy button is positioned
alongside the wrap control within eligible highlighted blocks.

Local verification: the new Node DOM fixture passed initialization,
accessible/icon state, synchronized controls, stored preference, denied
storage, unchanged source and output exclusion; JS syntax and Python test
compilation passed. Source asset registrations and Colab-only configuration
verified. All existing local regression gates passed, including all 51
Chapter 3 fingerprints. The workflow adds both Node and rendered browser
checks; existing gates remain intact. The local Chromium launcher exists
but the browser binary is absent, as is the Playwright download; Jupyter
Book/Sphinx are unavailable. Browser geometry, real rendered copy behavior,
cross-page preference and full hosted tests are therefore pending. No
deployment or consolidation.

## v1.3.03 Chapter 4 worked example narrative revision (2026-12-28)

Reconstructed from the exact milestone archive and v1.3.01 plus revised
v1.3.02 patch (Library revision 1); the earlier science-edit candidate is
excluded. See [worked-example narrative record](CHAPTER04_WORKED_EXAMPLE_NARRATIVE_v1.3.03.md).

Local verification passed:
- Seven named example structures with original question statements, exact
  inline/display mathematics in original order, original links, all four
  narrative headings, balanced nested directives, and unchanged surrounding
  source. All 25 cells and notebook metadata retained; all five code cells
  and outputs unchanged. Nine assignment problems intact except link markup
  to the retained Moseley_ex target. All visuals and historical assets unchanged.
- 17 active source pages, zero errors; all 51 Chapter 3 fingerprints passed.
- Seven release-note, two rendered-JS fixture and four Thebe-cleanup fixture
  tests passed (including expected unknown-script refusal).
- Four interactive models, mocked blackbody layout, three static figure
  models, Manim convergence and active-scene checks passed.
- Incremental archive checked against reconstructed v1.3.02; no deletions,
  changes to other chapters, workflow, configuration or test scripts.

No unapproved science corrections are applied. Local source checks do not
establish rendered layout or scientific acceptance; existing concerns remain
in the separate scientific-review record. Jupyter Book/Sphinx are not
installed locally; full clean build, rendered cross-reference/dropdown review
and hosted browser regressions remain mandatory. No deployment/consolidation.

## v1.3.02 revised candidate — typo-only scope

Reconstructed directly from v1.3.01 at author direction. All prior unapproved
science edits and the associated science-regression/workflow changes were
removed. The source and existing tests are the original baseline except
for the exact, enumerated typographical edits in the Chapter 4 notebook.
No executable code, mathematical content, numerical inputs or results,
stored outputs, figure blocks, video embed, historical files, other chapters,
Colab settings or workflow changed. The permanent science-change approval
rule is recorded in DESIGN_PRINCIPLES.md.

Local verification passed: 17 active pages, all 51 Chapter 3 fingerprints,
seven release-note tests, two rendered-JS fixture tests, four Thebe-cleanup
fixture tests, existing interactive physics and mock layout contracts, static
figure models, and both Manim convergence and active-scene tests.

See CHAPTER04_EDITORIAL_AUDIT_v1.3.02.md for the cell-specific edits and
unapproved scientific findings. Hosted build, rendered validation and browser
tests remain pending; no deployment or consolidation.

## Accepted starting point

The supplied v1.3.00 full-source archive is the author-accepted Chapter 3
milestone. See [Chapter 3 milestone acceptance](CHAPTER03_MILESTONE_ACCEPTANCE_v1.3.00.md)
for the original record, including all seven author visual approvals and hosted
candidate run 141153919899 (v1.2.06.04.06), deployed commit
5e0f44592547f0086d6e0b7cc745a60e48640bc3. That run reported 17 active source
and rendered pages without errors, 120/120 independent responsive cases
(96 viewport contractions and 24 manual Sandbox activations), Colab launch and
download checks, strict rendered cleanup and all existing gates. This is
historical hosted evidence; no separate exact-v1.3.00 or v1.3.01 hosted run
is asserted. The 51-entry visual preservation registry (47 earlier entries
plus four accepted interactive sources) is mandatory and unchanged.

## v1.3.01 documentation-only initiation (2026-12-27)

Active development is Chapter 4, [development map](CHAPTER04_DEVELOPMENT_MAP.md)
and [handoff](CHAPTER04_HANDOFF.md). All Chapter 4 notebook cells and source
assets were inventoried read-only. No scientific corrections, assets, notebook
outputs, workflow, test script or registry entries changed. The exact
accepted Chapter 3 record is preserved; its design-principles hash documents
the earlier milestone, not an immutable freeze of developer documentation.
Only the roadmap reference in that principles file is generalized; Chapter 2
and the homework template remain canonical formatting references.

Local results on the reconstructed v1.3.01 source:

| Existing check | Result |
|---|---|
| python tools/check_book.py --report (source only) | PASS: 17 active pages, zero errors |
| python tools/check_chapter03_visuals.py | PASS: all 51 fingerprints |
| python tools/test_release_notes.py | PASS: 7 tests; exact current notes extracted |
| python tools/test_rendered_js.py | PASS: 2 fixture tests |
| python tools/test_clean_rendered_thebe.py | PASS: 4 tests, including expected rejection of unknown script and idempotence |
| node tools/test_interactives.js | PASS: all four existing science models, integration/static accessibility |
| node tools/test_blackbody_layout.js | PASS: mock-DOM layout contracts |
| MPLBACKEND=Agg python Manim/figures/test_figure_models.py | PASS: three corrected static figure models |
| python Manim/revisions/test_bremsstrahlung.py | PASS: four-level convergence and conservation |
| python Manim/revisions/test_active_scene.py | PASS: single-cell active source and unchanged other scene cells |

Release archive verification: compare all original files directly against the
supplied full-source ZIP; only VERSION, README.md, Design/CHANGELOG.md,
Design/DESIGN_PRINCIPLES.md, Design/DEPLOYMENT_AND_CLEANUP.md,
Design/BASELINE_VALIDATION.md are modified; Design/CHAPTER04_HANDOFF.md
and Design/CHAPTER04_DEVELOPMENT_MAP.md are new. No deletions.
The incremental ZIP is rooted at the repository root and contains these eight
documentation/release files only.

Local limitation: Jupyter Book is not installed in this environment; the
accepted full-source archive contains no rendered _build/html. No new Jupyter
Book/kernel execution, full-page rendered validation, Colab launch/download
browser checks, 120 responsive Playwright cases or live visual review was
performed. Unit/fixture tests are not equivalent to those gates. The pinned
hosted workflow and its strict gates remain byte-identical to v1.3.00.
No new Manim rendering, deployment, tag or GitHub Release was performed.
The next authorized hosted run must execute all mandatory gates.

---

## Historical record (unchanged v1.2.01 text follows)

# v1.2.01 validation record

Scope: candidate patch generated from supplied 2026-12-27 ModernPhysics snapshot
09b81068b6cfe47a035bce1bfeec5693413bc425. No push, deletion, release or
deployment performed.

Completed in scratch:
- Active source checker: 17 pages, zero errors.
- Rendered checker run against the **existing, supplied** docs output (not a new
  build): 17 active pages plus index, zero errors for scanned local media and
  expected videos. Chapter 3 has 11 expected videos and Chapter 2 has seven;
  both sets were found in existing HTML.
- Deliberate missing Compton MP4 fixture: checker correctly fails; file restored,
  source checker passed.
- YAML parse and assertions: correct push/main, PR/main, workflow_dispatch
  triggers, build → deploy → milestone graph, upload of _build/html only.
- Version/changelog validation and release notes extraction passed.
- Notebook structural comparison to supplied source: only source lines in
  Chapter 3 cells 9 and 10 changed. Stored output and metadata unchanged.
  Both local path layouts independently load the same 30 CSV records as before.
- Numerical/code-cell smoke execution across active notebooks in isolated temporary
  directories: zero Python exceptions in available local NumPy/SciPy/Matplotlib/
  IPython environment, with MyST glue mocked and Millikan remote CSV redirected
  to local data. This verifies neither notebook-kernel integration nor actual
  figures produced by the pinned dependency stack.
- No Manim assets, Chapter 1 or 2 content, or other notebook cells changed.
- No browser rendering/visual acceptance of the new output yet; no comprehensive
  internal link or scientific accuracy validation concluded.

Pending: clean hosted install and actual Jupyter Book/Sphinx build using proposed
requirements, notebook-kernel execution, new HTML media, warnings, visual and
mobile/dark/light comparison, live deployment and Pages settings. Jupyter Book
was not installed in the execution environment; no new full build was verified.
Review workflow logs before deleting docs. Strict notebook execution may reveal
previously ignored errors; fix rather than enabling blanket allow_errors.

## v1.3.06.01 local model verification

Reconstructed v1.3.05 from milestone and incremental archives. All 12 local workflow commands passed (17 active pages, 51 Chapter 3 fingerprints, release notes, rendered JS fixture, Thebe cleanup fixture, interactive physics, blackbody layout, code wrap, figure models, bremsstrahlung, active scene, new Rutherford reference test). New test independently integrates ten signed trajectories and checks conservation and limits. Existing workflow checks retained; one additive test command. JupyterBook unavailable locally; hosted build, rendered checks, 120 responsive cases and word-wrap browser hotfix remain pending. No notebook or artwork changes.

## v1.3.06.02 local evidence

All twelve existing local workflow commands passed (17 active pages, 51 protected Chapter 3 assets, Rutherford independent ODE, release notes, rendered JS fixtures, Thebe cleanup, interactive models, blackbody layout, code wrap, figure models, bremsstrahlung, active scene). Candidate generation repeated with identical SVG/PNG SHA-256 hashes. Hosted build, browser matrix and visual author acceptance pending. Baseline reconstructed from milestone and available 1.3.04, 1.3.05, 1.3.06.01 overlays; intermediate word-wrap production/test patches not supplied separately in this runtime, so exact full v1.3.06.01 tree equivalence cannot be certified. Incremental package does not touch those files.

## v1.3.06.02.01 local evidence

Reconstructed baseline from v1.3.00 and available v1.3.04, v1.3.05, v1.3.06.01 and v1.3.06.02 overlays. Eleven of twelve workflow commands passed, including 17 active pages, 51 protected fingerprints and independent Rutherford model. Code-wrap command blocked by missing tools/test_code_wrap.js in reconstructed baseline; no wrap files or workflow changed. Four candidate assets regenerate byte-identically. Raster previews reviewed at 960 and 720 px; label placement refined, hosted browser and phone checks pending. No notebook or accepted artwork changes. Exact full baseline equivalence remains unverified because intermediate archives are missing.

## v1.3.06.02.02 — Compact contents layout

12 of 13 local source/model/fixture commands passed (17 active pages, 51 prior fingerprints, six new Rutherford fingerprints). Code-wrap Node test absent from reconstructed source; workflow still requires it. Jupyter Book unavailable. Local Chromium HTTP navigation blocked by administrator; instead measured archived Chapter 3 markup with available archived theme CSS inlined and scripts/media removed. Six viewport measurements: 390, 960, 1199 unchanged; at 1200 article 688→720 px, 1440/1920 article 854.4→886.4 px; secondary 272→240 px. Second theme matrix attempt timed out; not certified. Layout-only fixture, not fresh build or mobile drawer/scrollspy/interactive test. Outer 88 rem page cap retained to avoid changing primary navigation width. Hosted additive browser test checks stylesheet registration and desktop/mobile measurements; existing browser matrix and code-wrap gates remain required. No deployment.

## v1.3.06.03
13 local commands passed: active source, both fingerprint registries, Rutherford model and JS comparison, release notes, rendered JS and cleanup fixtures, interactive and blackbody tests, figure models, bremsstrahlung and active scene. 90 JS/Python cases; 57 fingerprints. Word-wrap source test unavailable; browser executable unavailable; hosted build and responsive checks pending. Reconstructed baseline lacks intermediate word-wrap source archives; workflow inherited from v1.3.06.02.02, with only additive test line.

## v1.3.06.04 integration

Author explicitly approved all six interactive criteria: graph proportions/right-side controls; trajectory geometry/context; typography/arrows/labels; impact parameter and energy controls; readouts/reset; responsive behavior and light/dark appearance. No revisions. F03 standalone and F04 static-first native tab-set integrated; accepted SVG and HTML copied byte-for-byte. Existing 57 hashes retained; five additional file hashes and two presentation-block hashes. Source checks and 90 JS/Python cases passed; 12 standalone Chromium cases passed via set_content (viewport contraction, not actual browser zoom). Full JupyterBook build, rendered tabs, iframe resizing and hosted regression matrix pending; loopback HTTP blocked locally, JupyterBook unavailable. Intermediate word-wrap archives absent from reconstructed baseline. Next v1.3.06.05 differential scattering geometry after hosted review.

## v1.3.06.04.01 — Book-wide reading-time banner (2026-12-28)

- Baseline reconstructed from v1.3.03.03 and all intermediate archives through v1.3.06.04, plus reading-banner plan. Both protection checkers passed: 51 Chapter 3 and 13 Chapter 4 fingerprints (11 file hashes and two notebook figure presentation blocks). No instructional notebook changes.
- Source check: 17 active pages, zero errors. Rutherford independent ODE and conservation/limiting-case tests, 90 JS/Python comparisons, release notes (7), rendered JS (2), Thebe cleaner (4), JS interactives, blackbody layout, code-wrap, figure models, bremsstrahlung and active scene tests passed.
- New reading metadata suite: 27 tests passed; rendered-publication validator fixtures: 3 passed. All 12 source and parsed example counts match (68 total). JupyterBook 1.0.4 parse-only HTML build via temporary execution-off config succeeded; exact banner validation passed. See READING_METADATA_GUIDE.md and reading-classification-audit.json.
- Full configured force-execution build blocked locally by kernel communications restrictions (IP resolver operation not permitted; kernel died). No production execution change. Parse-only render has 13 glue/reference warnings and missing five glued videos in existing rendered gate; Thebe cleaner passed (20 output pages, zero errors). Browser suite blocked by unavailable Chromium binary and denied browser download. No hosted acceptance claimed. All existing build, responsive and media gates remain required; new 72-case banner browser gate and exact semantic publication audit are additive.

## v1.3.06.04.02 — Rutherford interactive viewport optimization (2026-12-28)

- Candidate only: archived accepted interactive, active HTML, F03/F04 static figures and sources, both integrated notebook blocks, all 51 Chapter 3 hashes, reading metadata and every notebook remain unchanged. Both preservation checkers passed (64 fingerprints). Candidate hash recorded separately; author review required.
- New exhaustive candidate test passed all 7,171 discrete control states (101 impact parameters × 71 energies). Model JS is byte-identical, control markup is unchanged, equal scale is 2 units/fm, periapsis is continuously visible with minimum 49.08872-unit margin; arrow endpoints remain inset and minimum segment length is 24.00008 units. All prior Rutherford physics and 90 JS/Python cross-language cases passed.
- Local regression run: 17 active source pages with zero errors; 27 metadata and 3 publication fixture tests; 7 release-note, 2 rendered-JS and 4 cleaner tests; all existing interactive, blackbody, code-wrap, figure model, bremsstrahlung and active scene checks passed. Exact reading banner validation passed against the unchanged v1.3.06.04.01 parse-only HTML output (12 chapters). No new full book build attempted in this candidate-only release, given the previously documented kernel-socket restriction.
- Plot-only visual comparison generated from both actual interactive SVG render functions with Inkscape and inspected at default and maximum closest-approach y. Candidate browser suite was attempted but local Chromium executable is missing (exit 127); actual 12 browser cases remain required in CI. Previous hosted forced execution and responsive gates remain unchanged and pending hosted verification. No deployment, consolidation or author acceptance claimed.

## v1.3.06.04.02.01 — Rutherford interactive typography refinement (2026-12-28)

- New standalone candidate, author feedback addressed; 22-unit diagram labels, 18-unit ticks, 1 rem controls and explanatory text. Domain and equal scale remain unchanged; extended SVG margins and repositioned annotation text. Visual comparison rendered from actual JS-generated SVG and inspected at default and worst upper closest-approach settings.
- Both original and typography candidate full-domain tests passed (7,171 states each), including conservative text-box containment/intersection checks for the new candidate. Minimum periapsis margin and outgoing marker length unchanged. Original model and controls byte-identical; previous candidate preserved. All 64 accepted fingerprints passed.
- 17 active source pages passed; 90 JS/Python cases, Rutherford model, 27 metadata and 3 publication fixture tests, 8 release-note tests, rendered JS, cleanup, interactive physics, blackbody, code-wrap, figure model, active Manim scene and bremsstrahlung regressions passed. Exact reading banner validation passed against unchanged prior parse-only output (12 chapters).
- VERSION validation extended from at most five components to at most six, preserving the two-digit component rule and exact changelog lookup. Added positive/negative version fixture; milestone publishing regex unchanged.
- New browser mode attempted; local Chromium executable absent (exit 127). Actual visual overlap, controls and responsive browser checks remain required in CI; no new full book build attempted given unchanged integrated source and previously documented kernel startup restriction. No promotion, deployment or hosted acceptance claimed.

## v1.3.06.04.02.02 — Rutherford interactive line and marker refinement (2026-12-28)

- Author confirmed the text refinement and requested matching linewidth and marker scale. New standalone candidate retains viewport, fixed equal physical scale, typography, model, controls and readouts; all prior candidates and accepted integrated assets unchanged. Both preservation checkers passed (64 fingerprints).
- Full-domain lineweight test passed all 7,171 states, including conservative label/circle clearance, actual rotated arrow-vertex/stroke inset, and prior continuous-trajectory and geometry checks. Minimum periapsis margin 49.08872 SVG units, minimum directional segment 30.00005. Both earlier candidate test modes passed separately (7,171 states each); independent Rutherford validation and 90 JavaScript/Python cases passed.
- Source check 17/17; reading metadata 27, validation 3, release notes 8, rendered JS 2, cleanup 4; prior JS interactive, blackbody, code-wrap, figure model, bremsstrahlung and active scene gates passed. Exact reading banner check against unchanged previous parse-only output passed (12 chapters). No new full executed build attempted (unchanged active source and previously documented local kernel restrictions).
- Default and maximum closest-approach y comparison rendered from the actual candidate SVG using Inkscape and inspected. Chromium executable still unavailable locally (exit 127); additive responsive browser suite remains required in hosted CI. No deployment, author acceptance of new overall candidate, or consolidation claimed.

## v1.3.06.04.03 — Final Rutherford interactive acceptance and integration (2026-12-28)

- Author explicitly accepted all four final visual criteria, with no pending items or revisions. Prior viewport and typography feedback resolved, and exact promotion specifically authorized. See CHAPTER04_RUTHERFORD_FINAL_ACCEPTANCE_v1.3.06.04.03.md. Candidate copied byte-for-byte to existing active path; source, active and rendered SHA-256 all match 5ec19764f8b2adde7cf754f68ff4208b23b8ec299d9293104600906740ffdfdd. The original accepted version/source/hash and historical candidate snapshots retained. Only one previous active hash replaced; 63 unaffected checks unchanged and one versioned accepted candidate hash added. Both registry checkers passed (65 total: 51 Chapter 3, 12 Chapter 4 file hashes, 2 presentation hashes).
- Independent Rutherford physical model and 90 JS/Python cases passed. All three historical candidate test modes and new integrated mode passed 7,171 settings each. Active trajectory, periapsis and marker clearance, conservative label boxes, model/control byte identity, exact view and marker parameters passed. Original scientific and static assets and all notebooks unchanged.
- 17 active source pages, 27 reading metadata and 3 publication fixtures, 8 release-note, 2 rendered-JS and 4 cleanup tests passed; prior JavaScript interactives, blackbody, code-wrap, figure model, active Manim and bremsstrahlung checks passed. Shared browser geometry helper preserves prior candidate checks and extends the actual integrated standalone and iframe controls/settings.
- Full configured force execution attempted and blocked at Chapter 1 kernel startup (local socket operation not permitted; kernel died). Temporary execution-off parse-only JupyterBook 1.0.4 build succeeded with 13 glue/reference warnings. Exact built interactive hash, F03/F04 figure presence, static-first Figure/Interactive tab order, accessible title, local iframe source, fallback link and shared caption verified. Exact reading banner validation passed (12 chapters). Thebe cleaner processed 20 pages with zero errors. Existing rendered check reported five missing glued videos in Chapters 2/3 because cells were not executed; strict executed build and all original media gates retained. Temporary local config removed, production execution remains force. Existing browser gate attempted but executable absent (exit 127); hosted responsive, iframe resizing and actual browser checks pending. No deployment or consolidation.

## v1.3.06.05 — Differential scattering geometry (2026-12-28)

- Candidate-only release: new original F05 SVG/PNG and generator, separately registered hashes and four tests. Boundary order, exact spherical ring geometry and orthographic projection, first-order area/solid-angle/cross-section limits at eight angles, candidate source/image identity and unchanged existing F05 passed. Regenerated both images locally; hashes match. Full-size and 700 px raster preview reviewed. Proposed integration width up to 900 px, actual phone and responsive layout pending author review and browser verification.
- Source check 17/17; all 51 Chapter 3 assets and 12 Chapter 4 file hashes plus 2 presentation blocks passed (65 checks). Independent Rutherford 10 signed trajectories and 90 JS/Python cases passed; all four exhaustive modes (7,171 settings each) passed. Reading metadata 27, publication fixtures 3, release notes 8, rendered JS 2, Thebe cleanup 4, prior interactive JS, blackbody, code wrap, figure models, bremsstrahlung and active scene checks passed.
- Existing parse-only rendered output from v1.3.06.04.03 revalidated: exact integrated interactive bytes and 12 reading banners passed. No new executed/parse build attempted because all active instructional and rendering sources remain byte-identical; previous force-kernel and missing Chromium limitations remain. Chromium version probe confirms missing binary. No claim of hosted or browser acceptance; all strict checks remain. Add candidate test to existing CI without altering build/deploy policy. No integration, deployment, consolidation or handoff.
- Incremental archive compared by SHA-256 against v1.3.06.04 and successive five patches through v1.3.06.04.03; no deletions, no unrelated changes, all instructional notebooks and previously accepted assets identical.

## v1.3.06.05.01 — F05 beam trajectory refinement (2026-12-28)

- Author approved all four original F05 criteria; requested example trajectory from beam. Retained original candidate, generator and hashes. Exact Coulomb path added to new independent candidate; three targeted tests passed (pixel-identical incident panel and preserved geometry, energy/angular momentum and finite detector hit inside ring, separate registry). Original four differential scattering tests passed; rerendered candidate hashes remained exact. Inspected 700 px preview.
- Source pages 17/17, all 65 prior fingerprints, 10 signed reference trajectories, 90 JavaScript/Python cases, 8 release note tests, reading metadata 27 and validation fixtures 3 passed. Previous parse-only output revalidated exact Rutherford asset and 12 banners. Existing regression gates unchanged, additive candidate test added to CI. No new build/browser run for this unintegrated candidate; prior hosted and kernel/browser limitations remain. Prior exhaustive interactive tests remain valid on unchanged interactive but were not rerun in this review.
- Incremental ZIP compared against v1.3.06.05 reconstructed source. No deletions or modifications to notebooks, active assets or original F05 files. Await explicit trajectory acceptance before integration; no deployment, consolidation or handoff.

## v1.3.06.05.02 — F05 acceptance and integration (2026-12-28)

- Author explicitly accepted the revised trajectory and authorized integration; all five criteria recorded. Exact accepted SVG promoted, linked as native Fig. 4.5 / fraction-scattered-fig. Source and rendered SHA-256 7c067fd2301f6157f1a7d64ea00ab3c6481340d336c17f15397443b484a5d471. All 65 prior checks passed plus 14 F05 files and one presentation block (80 total). Historical candidate manifests/artifacts and original textbook image unchanged; original preintegration differential test archived exactly and active test updated to verify the authorized integration. Seven original F05 scientific and trajectory tests passed.
- Source 17/17, 10 signed Rutherford ODE/model cases, 90 JavaScript/Python cases, four exhaustive modes each 7,171 states, reading metadata 27, publication fixtures 3, release notes 8, rendered JS 2, Thebe cleanup fixtures 4, existing JS interactive/blackbody/code wrap, figure models, bremsstrahlung and active scene passed.
- Strict force-execution build attempted and failed at Chapter 1 kernel startup (local network/interface/socket operation not permitted). Temporary execution-off JupyterBook build succeeded with 13 warnings; temporary config removed, production remains force. Exact rendered F05 figure ID, native numbering, image bytes, width class, alt and caption reference passed; exact rendered Rutherford interactive passed. Thebe cleanup processed 20 pages, zero errors. Existing rendered gate reported the same five missing Chapter 2/3 glued videos because cells could not execute. All 12 exact banner comparisons passed; only Chapter 4 caption word counts changed by +21; both estimates, example counts and revision dates unchanged.
- New hosted browser gate for desktop/tablet/phone, each light/dark and viewport contraction at 100%/120%; local attempt blocked by absent Playwright Chromium. Hosted verification including real zoom and mobile readability remains required; not claimed complete. No build/media/browser gate weakened. No deployment or consolidation.
- Exact incremental reconstruction against v1.3.06.05.01 confirms no deletions and only the F05 block in cell 6 changed in any notebook, with all other cell data and metadata identical.

## v1.3.06.06 — Bohr orbital and energy diagrams (2026-12-28)

- Candidate-only F06 release. Original local reproducible SVG/PNG pairs for five scale-true Bohr orbits and five energy levels on a linear scale. Four F06 tests passed (chapter-rounded constants and standing-wave identity; actual circle radii, aspect and particle positions; exact energy lines, annotation clearance, ionization zero; candidate fingerprints, SVG/PNG ratios and unintegrated notebook). Both generated image pairs rerendered with matching hashes. Actual 650 and 500 px previews reviewed, proposed native complementary tabs pending author approval; browser/mobile legibility and actual zoom not claimed.
- All 80 previous protection checks passed (51 Chapter 3, 14 Rutherford, 15 F05). Source 17/17, 7 F05 tests, 10 signed Rutherford reference trajectories, 90 JS/Python comparisons, four exhaustive modes 7,171 states each, reading metadata 27 and publication fixtures 3, release notes 8, rendered JS 2, Thebe fixtures 4, prior interactive JS/blackbody/code-wrap, Matplotlib figure models, bremsstrahlung and active scene passed.
- Existing parse-only rendering from v1.3.06.05.02 revalidated: exact F05 and Rutherford asset bytes, native F05 figure number and alt/credit, and all 12 reading banners. No new build/browser run because all active instructional/rendering sources unchanged; prior socket/kernel and Chromium limitations, missing glued media in parse-only build and all full hosted gates remain in force. Added candidate tests without weakening workflow. No integration, deployment, consolidation or handoff.
- Incremental archive compared by SHA-256 against reconstructed v1.3.06.05.02; no deletions or unrelated changes, all notebooks, reading metadata, original artwork and accepted assets byte-identical.

## v1.3.06.06.01 — F06 acceptance and integration (2026-12-28)

- Four explicit author approvals, no revisions, integration authorized. Exact accepted SVG bytes promoted to native Fig. 4.6 / hydrogen-energy-fig, Orbital radii first, Energy levels second; single shared caption and HyperPhysics reference. Both original candidates, source generator, original GIF and historical test preserved. All 80 prior plus 12 F06 file hashes and one presentation block passed (93 total). All four F06 physical/geometry/candidate tests passed; preintegration notebook assertion updated only for authorized promotion.
- Source 17/17; F05 seven tests, Rutherford ten signed trajectories, 90 JS/Python cases, all four exhaustive modes 7,171 settings each, reading metadata 27 and publication fixtures 3, release notes 8, rendered JS 2, Thebe cleanup fixtures 4, prior JS interactive/blackbody/code-wrap, Matplotlib figure models, bremsstrahlung and active scene checks passed.
- Strict force-execution build attempted; failed at Chapter 1 kernel startup due to local socket/network-interface operation not permitted. Temporary execution-off JupyterBook build succeeded with 13 warnings; temporary config removed, production remains force. Exact rendered F06 SVGs, native tab order/default, associated radio/label/panel, Fig. 4.6, alt and shared caption verified; exact F05 and Rutherford assets also passed. Thebe cleanup scanned 20 pages with zero errors; existing rendered gate reported five missing prior glued Chapter 2/3 videos because cells were not executed. All 12 exact reading banners passed; only Chapter 4 caption conceptual words decreased by six, all displayed estimates, examples and dates identical.
- Added strict hosted responsive browser test for each native tab, restoring first tab, intrinsic fit and containment, desktop/tablet/phone, light/dark and 100/120% viewport contraction. Local attempt blocked by missing Playwright Chromium browser. Real browser zoom and mobile readability remain hosted review requirements; no original source, build, media or browser gate weakened.
- Exact incremental reconstruction against v1.3.06.06: no deletions; only F06 figure block in cell 13 changed in any notebook, all remaining cell data, outputs and metadata equal. No deployment, consolidation or handoff.

## v1.3.06.07 — Hydrogen spectra (2026-12-28)

- Candidate-only F07 release. Two original reproducible SVG/PNG pairs: calculated visible Balmer emission and matching absorption from n=2, plus schematic downward Lyman/Balmer/Paschen transitions. Four new F07 tests passed (Chapter 3 reduced-mass vacuum model and calibrated wavelengths/series limits, actual spectrum line locations and equal heights/widths with ≥3:1 stroke-background contrast, actual arrow direction/anchors and spectral grouping, candidate hashes/PNG-SVG ratios and unintegrated notebook). Regenerated both pairs; hashes identical. 700 and 500 px actual preview inspected; proposed original illustration tab and experimental attribution require author acceptance. No new measured data or photograph reproduction.
- All 93 preceding protection checks passed (51 Chapter 3, 14 Rutherford, 15 F05, 13 F06). Source 17/17, four F06 tests, seven F05 tests, ten signed Rutherford trajectories, 90 JS/Python cases, all four exhaustive modes 7,171 states each, reading metadata 27 and publication fixtures 3, release notes 8, rendered JS 2, Thebe cleanup fixtures 4, existing JS interactive/blackbody/code-wrap, figure models, bremsstrahlung and active scene passed.
- Existing v1.3.06.06.01 parse-only output revalidated: accepted F06 native tabs, alt/caption and both SVG bytes, exact F05 and Rutherford, all 12 reading banners. No new build/browser run, since all instructional/rendering sources remain identical; prior force-kernel and Chromium restrictions, five missing glued videos in parse-only output and full hosted gates remain. Add new candidate tests without weakening existing workflow.
- Exact incremental reconstruction against v1.3.06.06.01 verifies no deletions and no changes to active notebooks, reading metadata, original image or accepted artwork. No integration, deployment, consolidation or handoff.

## v1.3.06.07.01 — F07 logarithmic energy-level refinement (2026-12-28)

- Three original criteria explicitly accepted; remaining transition spacing revision requested. New versioned transition-only candidate places exact reduced-mass binding energies on inverted logarithmic axis, same photon energies as spectrum, downward arrows and same series/color grouping. Original F07 files, including approved spectrum, byte-identical. Three additive tests passed for physical energy differences, actual logarithmic axis (equal multiplicative spacings) and downward artist anchors/colors/bounds, and original/new candidate identity. Regeneration produced same SVG/PNG fingerprints. 700 px preview inspected.
- Source 17/17, all 93 prior protection checks, four original F07 tests, four F06 tests, 10 signed Rutherford trajectories, 90 JavaScript/Python comparisons, 27 reading metadata/3 validation fixtures, eight release-note tests passed. Existing parse-only HTML from v1.3.06.06.01 revalidated exact F06/F05 and Rutherford assets and 12 reading banners. No new build/browser run for unintegrated candidate; prior local kernel/Chromium limitations and hosted gates remain. Previously passed exhaustive interactive and unrelated gates retained unchanged, not rerun in this targeted review.
- Exact archive reconstruction against v1.3.06.07 verifies no deletions or changes to notebooks, accepted figures, original F07 candidates or reading metadata. Await final transition approval; no integration/deployment/consolidation/handoff.

## v1.3.06.07.02 F07 acceptance and integration

All four author approvals recorded. Exact accepted SVGs and original experimental GIF in native Fig. 4.7 tabs; original caption context and credit retained. See Design/CHAPTER04_F07_FINAL_ACCEPTANCE_v1.3.06.07.02.md and CHAPTER04_F07_ACCEPTED_BASELINE.json. Historical candidate tests retained using preintegration source fixture; active source/rendered/browser gates added. Hosted verification pending. Next v1.3.06.08 characteristic X-ray transitions.

Local results: 111/111 protection checks, 17/17 active pages, 4 original F07 and 3 logarithmic tests, 4 Bohr tests, 90 Rutherford comparisons, release notes and word-wrap passed. Reading validation unit tests 3/3 passed; metadata suite had 21 passes, five skips and one error due to missing docutils. JupyterBook unavailable; rendered numbering, image publication, reading estimates and browser checks not verified locally. Hosted gates remain mandatory.

## v1.3.06.07.03 — Responsive Figure Regression Hotfix

Hosted run 141670340067 built the book and passed the existing 120 responsive cases and 12 Rutherford cases, then failed F05 at 1440px/light/100%: outer width 822.40625px, image width 806.40625px, symmetric 8px insets. The old assertion used the outer width. Measure computed padding and borders separately on each side; retain 3px sizing and centering, 0.02 aspect ratio and 2px containment tolerances. F06/F07 already measured panel content boxes; use the same shared helper without changing intrinsic width or 60vh caps, tab activation, or case matrix. Add six geometry unit tests to CI. Local results: 111/111 protected checks, 17/17 active pages, six geometry unit tests, 24 synthetic Chromium cases using actual production CSS (not built chapter), eight release-note tests, three F05 trajectory, four Bohr, four historical F07 and three logarithmic tests passed. JupyterBook/Docutils unavailable; full rendered chapter/browser tests and hosted deployment remain pending. No production CSS, notebooks, assets or reading metadata changed. No deployment, consolidation or handoff. Next: verify hosted run before F08.

## v1.3.06.07.04 — Bohr Diagram Layout Refinement

Author authorized F06-specific layout trials. Separate 11.5 × 6 inch landscape candidates move explanatory text right, preserving data coordinates, linear energy scale, labels and existing artwork. Local checks: 60/60 Chapter 4 protections, 17 active pages, four original Bohr tests, two new layout tests and eight release-note tests passed. Chapter 3 working checkout is incomplete/stale relative to milestone registry; full 51-check current-source verification unavailable. No protected source changes in this patch. Hosted responsive fit and author acceptance pending; at width-limited sizes the landscape diagram may not enlarge. No integration or deployment.

## v1.3.06.07.04.01 — Bohr Annotation Panel Refinement

Author approved orbital layout, energy-level layout, right-hand text and consistent proportions/typography. Requested grouped orbital annotations with tinted backgrounds and shadows. Three equal panels added only to orbital candidate; energy candidate and published assets unchanged. Two panel tests, two prior layout tests, four Bohr tests and 60 Chapter 4 protection checks passed. Left 64% of orbital PNG pixel-identical; both new formats regenerate byte-identically. Current reconstructed checkout has 22 Chapter 3 fingerprint mismatches; all 111 requirements retained, full hosted verification pending. No integration or deployment.

## v1.3.06.07.05 — Refined F06 Acceptance and Integration

All seven explicit author approvals recorded in the active F06 registry. Exact accepted orbital panel SVG (.04.01) and landscape energy SVG (.04) promoted; only two existing published graphical hashes superseded. Historical registry and original candidates retained. Notebook, CSS, caption, figure number, attribution and reading metadata unchanged. 125 total active protection requirements (51 Chapter 3, 14 Rutherford, 15 F05, 27 F06, 18 F07). Local Chapter 4: 74/74; original Bohr 4/4, layout 2/2, panel 2/2, geometry 6/6, release notes 8/8, active pages 17/17. Twelve Chromium synthetic native-radio fixtures with milestone intrinsic-fit CSS and exact SVGs passed sizing, centering, aspect and tab stability (three widths, two themes, two zoom settings). Full rendered browser test blocked by local HTTP policy; JupyterBook/Docutils unavailable. CI retains all gates and adds layout/panel tests and F06 tab size stability. Hosted verification required. No deployment or consolidation.

Chapter 3 investigation: all 51 milestone hashes match the accepted v1.3.00 archive. Current reconstructed checkout has 22 mismatches (16 missing, 6 different); each matches the state in supplied ModernPhysics-main.zip, not introduced by this update. No Chapter 3 files changed or included. Do not infer current remote status from stale archive. Full current-source acceptance remains pending.
- Chapter_3/thomson_crt_schematic.png: different
- Chapter_3/hydrogen_balmer_spectra_comparison.png: different
- Chapter_3/PhotoelectricStoppingPotential_Zn.png: different
- _static/videos/XRayBremsstrahlung.mp4: different
- _static/images/XRayBremsstrahlung_final.png: different
- Manim/Experimental_Quantum_manim.ipynb: missing
- Manim/figures/spectral_and_crt.py: missing
- Manim/figures/zinc_stopping_potential.py: missing
- Manim/revisions/bremsstrahlung_model.py: missing
- Manim/revisions/XRayBremsstrahlung_revised.py: missing
- Manim/provenance/Experimental_Quantum_manim_original.ipynb: missing
- Manim/revisions/XRayBremsstrahlung_single_cell.txt: missing
- Manim/figures/backgrounds/hydrogen_original.webp: missing
- Manim/figures/hydrogen_hybrid.py: missing
- Manim/figures/backgrounds/hydrogen_plot_free.png: missing
- Chapter_3/compton_apparatus_panel.png: missing
- Chapter_3/compton_data_panel.png: missing
- Manim/figures/compton_panels.py: missing
- _static/blackbody-radiation-v1.3.html: different
- _static/photoelectric-effect.html: missing
- _static/hydrogen-spectral-series.html: missing
- _static/compton-scattering.html: missing

### v1.3.06.08.01
See `FIGURE_REPRODUCIBILITY.md` for the hosted failure, local replay and limitations. Existing acceptance registries unchanged.


## v1.3.06.08.03 — F08 Acceptance and Integration

All five author criteria approved for v1.3.06.08.02. Exact SVGs promoted without regeneration; native static-first tabs preserve xray-transition-fig and OpenStax reference. Existing 125 requirements retained; 11 additional F08 checks (10 file hashes and one presentation block). Hosted baseline v1.3.06.08.01 run 141742703240 accepted per prior review. New hosted build and responsive matrix pending. Next: v1.3.06.09 Moseley experimental graph.

## Security-aware reproducibility — v1.3.06.08.04
Security updates supersede historical pins. Record old versions for provenance only; never require installation of known vulnerable dependencies. Preserve accepted SHA-256 fingerprints and run portable scientific and deterministic tests in maintained environments. Audit resolved build, figure and Manim dependencies before milestone publication; review legacy Conda manifests separately and resolve findings before author milestone approval. No accepted artwork regenerated. Patched runtime and online advisory audit pending (local network unavailable).

## v1.3.06.09 — Moseley Experimental Graph (2026-12-29)

Hosted baseline evidence: supplied logs_142163217484.zip, book-validation(20261229-170611).zip and remaining Dependabot screenshot. Run 142163217484: 17 active/rendered pages with zero errors; 136/136 protection checks; patched-to-13.0.0 portable generation (Matplotlib 3.11.2); full book build and responsive browser suites including 120 interactive cases, F05–F08, Rutherford, contents, code wrap and reading-time banners; deployment reported success; development release did not create a milestone GitHub Release. This is baseline evidence, not a new v1.3.06.09 hosted run. Remaining ImageMath alert not closed; milestone audit skipped in this development run.

Local source recovered from existing v1.3.06.07.01 checkout overlaid by supplied cumulative archives through .08.04. Independently verified all 136 source protections: Chapter 3 51, Rutherford 14, F05 15, F06 27, F07 18, F08 11. F06–F08 registry SHA-256 and presentation blocks verified directly because BeautifulSoup is unavailable; their exact complete scripts and rendered checks remain hosted gates. No Chapter 3 mismatches in this recovery. The source checker passed all 17 active pages. Byte comparison against recovered baseline verifies no notebook, published asset, CSS, reading metadata, dependency manifest or accepted registry changed; no files removed.

Local existing regression commands: 23 of 24 passed; reading metadata suite reported 21 passes, five skips and one error from missing Docutils (title insertion); this is an environment limitation, not a verified source failure. Candidate tests: 4/4 passed (historical totals/anchors, unit conversion and approximate laws, candidate hashes, two independent generation runs including bounds and dimensions). Matplotlib 3.10.8, NumPy 2.3.5, Pillow 13.0.0. JupyterBook/Docutils unavailable: full local build and rendered chapter browser suites not run. No new hosted deployment initiated. All existing gate commands retained, one additive candidate test added. F09 remains outside the published notebook until approval.

Security audit: see SECURITY_EXPOSURE_v1.3.06.09.md. No direct affected arithmetic identified; indirect coverage is incomplete; no alert dismissed, no gate weakened. Milestone printf correction tracked for completion before v1.4.00.


## v1.3.06.09.01 — F09 Two-Column Legend Refinement

Candidate tests 5/5 passed, including exact SVG physical-axes identity with .09, source data, physics, candidate hashes and two fresh reproductions. Local raster difference restricted to legend rectangle (1654,99)–(1951,479) in 2070×1080 original canvas. No difference elsewhere. All 136 protected source requirements independently passed (51 Chapter 3, 14 Rutherford, 15 F05, 27 F06, 18 F07, 11 F08); all 17 active pages pass. F06–F08 verified directly against accepted registries because BeautifulSoup remains unavailable. Existing workflow gates unchanged. Full rendered/browser suites and remaining existing regression commands not rerun for this candidate-only change; prior local Docutils limitation remains. No integration or deployment.


## v1.3.06.09.02 — F09 Acceptance and Integration

All four original author criteria and the revised two-column legend explicitly approved. Exact v1.3.06.09.01 SVG copied to Chapter_4/F09-moseley-experimental.svg without regeneration. Single native figure retains moseley-experiment-fig, proposed caption and both historical and OpenStax references. Existing custom-wide-figure CSS used (up to 900px, intrinsic aspect ratio); no production CSS change. 136 previous protections plus 11 F09 file hashes and one presentation block = 148. Local: 148/148 protections, 17/17 active pages, four F09 data/physics/hash/legend tests, six geometry tests, eight release-note tests, YAML parse, synthetic rendered-parser fixture and 12 Chromium set_content geometry fixtures passed. Full F09 reproduction test blocked by installed Pillow 12.3.0 below required 13.0.0; no vulnerable dependency installation or accepted artwork regeneration. JupyterBook/Docutils absent; HTTP browser invocation blocked by administrator policy; full rendered build and hosted responsive suite pending. All existing gates retained, three additive F09 invocations. Security alert and milestone printf issue remain open, no gate changes. No deployment, consolidation or handoff. Next: v1.3.06.10 Franck–Hertz candidates after hosted acceptance.

## v1.3.06.10 — Franck–Hertz Apparatus and Experimental Graph (2026-12-29)

Reconstructed v1.3.06.09.02 baseline by overlaying its supplied incremental archive onto the existing v1.3.06.09.01 source. No new hosted baseline log supplied. All 148 prior source protections verified: Chapter 3 51, Rutherford 14, F05 15, F06 27, F07 18, F08 11, F09 12. F06–F08 exact registry file SHA-256 and presentation block SHA-256 checked directly because BeautifulSoup is unavailable; complete checker scripts remain hosted gates. All 17 active pages passed source validation. Four candidate tests passed (29 original marker readings/calibration, excitation spacing, candidate/PDF identity, separate-process reproducibility and dimensions). Matplotlib 3.10.8, NumPy 2.3.5, Pillow 13.0.0. Two artwork previews inspected at reduced width; generation asserts all visible text lies within the canvas. No accepted artwork was regenerated.

Existing local regression commands: 24 of 25 passed, including F09 reproducibility, four Rutherford viewport commands, geometry, release notes, Manim scientific checks and JavaScript suites. Reading metadata: 21 passed, five skipped, one error (missing Docutils for title insertion); unchanged dependency limitation. YAML parsed. New rendered-reference link/hash check passed a synthetic HTML fixture with the exact PDF; full JupyterBook build and live rendered/responsive tests not run locally (JupyterBook/Docutils unavailable). Added two CI invocations without changing any existing workflow step. Hosted verification still required.

Author explicitly requested the original paper in the repository for students; exact source PDF included under _static/references and cell 23 caption link added without changing visible words. Byte comparison confirms every other notebook cell, all published artwork, all reading metadata, all dependency manifests, production CSS, prior protection registries and other chapters unchanged. No removed files. Security alert and milestone printf issue remain open; no security gate changes or alert dismissal. No candidate artwork integration, deployment, consolidation or handoff.

## v1.3.06.10.01 — F10 and F11 Acceptance and Integration

Author approved all four criteria without revisions. Exact SVG copies verified; original candidate registry and archived candidate-era test hash retained. Active Franck–Hertz test preserves historical file hash verification and deterministic regeneration while updating the obsolete candidate-only presentation assertions to require exact active SVGs and attributed references. Existing generator, data, PNGs, SVG candidates, and local original PDF unchanged. No other scientific content edited; notebook comparison confirms only its two authorized figure blocks changed. All reading metadata, other chapters, production CSS, dependency manifests and earlier accepted artwork unchanged.

Local verification: 166/166 protections (51 Chapter 3, 14 Rutherford, 15 F05, 27 F06, 18 F07, 11 F08, 12 F09, 18 F10–F11). F06–F08 source hashes and exact presentation blocks independently checked directly because BeautifulSoup is unavailable; existing complete hosted scripts unchanged. All 17 active pages pass; four Franck–Hertz tests pass including same-environment fresh-process reproduction; eight release-note tests, six geometry unit tests, reading-validation fixture, rendered JS, Thebe cleanup and code-wrap tests pass. Synthetic rendered-HTML fixture passes both F10/F11 exact-image/number/alt/credit checks and exact local PDF verification. Reading-metadata suite: 21 pass, five skip, one error due to absent Docutils (same baseline limitation). No JupyterBook installed; no runnable Chromium (Playwright browser absent and system launcher lacks browser executable), so full book build and new 24-case geometry matrix could not be run locally. Prior v1.3.06.10 24/25 existing regression commands passed; entire unrelated suite not rerun this integration. New hosted source, rendered and browser checks added, and exact comparison confirms all existing workflow steps/commands remain. No hosted acceptance evidence supplied for v1.3.06.10 or new release. Security alert and milestone printf issue remain tracked. No deployment, consolidation or agentic handoff.

## v1.3.07 — Chapter 4 Media Development Planning

Author explicitly approved seven development scopes (three interactives, classical collapse Manim, existing video standardization, laboratory video, optional historical Hertz video), no additional directions. Plan records separate candidate and acceptance/integration releases, protected presentation migration rules, physical validation criteria and media-source verification requirements. No candidate built, no instructional or media files modified, no video playback or Manim render claimed. Baseline v1.3.06.10.01; deployed-page audit showed earlier F09–F11 presentation, not exact hosted acceptance evidence.

Local source verification: 166/166 protections (51 Chapter 3, 14 Rutherford, 15 F05, 27 F06, 18 F07, 11 F08, 12 F09, 18 F10–F11). F06–F08 exact file and presentation fingerprints verified directly because BeautifulSoup unavailable; full hosted scripts retained unchanged. All 17 active pages pass source validation; eight release-note, four Franck–Hertz and six geometry unit tests passed. Byte comparison against baseline confirms documentation/VERSION-only changes, no removed files; all notebook bytes, published/candidate artwork, PDF, existing source tests, registries, CSS, metadata, dependency manifests and workflow unchanged. No full hosted build or browser rerun for planning-only release; prior acceptance remains pending. The outstanding security advisory and milestone printf issue are planned for final v1.3.08 verification/correction before v1.4.00. No deployment, consolidation or agentic handoff.

## v1.3.07.01 — Existing Video Presentation Standardization (2026-12-29)

Candidate-only release. The original YouTube page identifies the verified Veritasium channel and duration 2:16; playback did not advance beyond 0:00, captions control visible but caption language/quality not verified, and direct embed navigation returned Error 153. No live playback success claimed. See candidate audit, exact MyST source, standalone HTML and registry. Original notebook/cell and all accepted media unchanged.

Local: 166/166 previous protections, including 51 Chapter 3, 14 Rutherford, 15 F05, 27 F06, 18 F07, 11 F08, 12 F09 and 18 F10–F11. F06–F08 verified directly against exact source/presentation registries (BeautifulSoup unavailable); complete original hosted checkers unchanged. All 17 active pages pass source validation. Candidate source test passed (hashes, unchanged original cell and preview parity, player attributes and fallback). Browser test attempted but Chromium executable missing; 12 new layout/keyboard cases pending hosted execution. No full JupyterBook build or responsive suite claimed. No production CSS, notebook, dependency or security-gate changes. Two additive workflow commands; no previous commands removed or weakened. No deployment, consolidation or handoff; author and hosted media verification pending.

Eight release-note tests and six figure-geometry unit tests passed; workflow YAML parsed. Exact whole-source comparison to v1.3.06.10.01 plus the v1.3.07 planning ZIP confirms 12 changed/new paths, zero removals, and only the two added invocations in the workflow. All published assets, original notebook bytes, historical paper, reading metadata, existing tests/registries and dependency manifests remain identical.

## v1.3.07.01.01 — Thomson Video Acceptance and Integration (2026-12-29)

All five author criteria explicitly approved, no revisions, including embedded playback and captions. Earlier independent playback buffering/Error 153 retained in candidate audit; no new independent playback success claimed. Exact accepted snippet replaces only the raw video block in cell 0, original cell and candidate-era test archived and checked against original candidate registry. All scientific text, remaining cells, figure assets, assignments, historical references, reading metadata and dependencies preserved.

Local: 166/166 prior protections plus 11/11 new Thomson checks (177 total); F06–F08 exact file and presentation checks independently applied to their registries because BeautifulSoup unavailable, complete hosted checkers unchanged. All 17 active pages pass; candidate gate passes historical hashes and exact integration; optional multimedia count alone increases, required reading and worked-example counts unchanged. Eight release-note and six geometry unit tests passed, rendered HTML fixture positive/negative (missing fullscreen) and smart-quote title check passed; YAML parsed. Existing reading metadata tests: 21 passed, five skipped, one error (missing Docutils, pre-existing local dependency limitation). Both standalone and native browser commands attempted but Chromium executable unavailable; new 12 native cases and existing 12 standalone cases pending hosted execution. JupyterBook unavailable locally; stale existing HTML not used as a new build. No existing workflow invocation removed, three additional gates. Full hosted build/CI pending, no deployment, consolidation or handoff.

## v1.3.07.02 — Franck–Hertz Experiment Interactive (2026-12-29)

Candidate only. Five candidate tests passed, including exact historical data calibration, independent numerical comparison of energy/collection, deterministic generation, JavaScript UI state fixture and source/preview/proposal integrity; both embedded scripts pass Node syntax. All 177 existing protections passed (166 figures/reference/presentation protections and 11 Thomson checks); F06–F08 directly verified against exact original registries due to absent BeautifulSoup, full hosted gates unchanged. All 17 active pages source-validated. Eight release-note tests, four original Franck–Hertz tests, six figure-geometry tests passed. Local standalone browser attempt could not launch Chromium (missing executable). New 16 viewport/theme/zoom cases and iframe activation/expansion tests remain hosted; no visual inspection or full book build claimed. Native rendered F11 verification required at integration. No accepted asset regenerated, no notebook/production CSS/dependency/reading metadata changes. Only two additive workflow commands. Security alert and milestone printf issue unchanged. No integration, deployment, consolidation or handoff.

## v1.3.07.02.01 — Franck–Hertz Interactive Simplification (2026-12-29)

Author requested simplified display and combined graphs, not approval. Three new combined-candidate tests passed, including exact model/data and proposed tab bytes, independent mapping of each of the 29 historical markers to the historical axis and model breakpoints to the fraction axis, retarding-voltage effects, compact UI controls/reset and candidate fingerprints. First candidate's five tests passed unchanged. All 177 pre-existing protections passed (direct F06–F08 registry comparison due to missing BeautifulSoup); 17 active pages and eight release-note tests passed; YAML parsed. Local Chromium missing executable, browser check cannot run; 16 responsive cases and iframe activation/expansion pending hosted verification. Only additive gates; no production notebook, assets, metadata, dependency or CSS changes. Original candidate retained with historical evidence. Next v1.3.07.02.02 only after explicit approval.

## v1.3.07.02.02 — Franck–Hertz Interactive Closure

Author decision to skip, not acceptance; no integration. 177/177 prior protections passed (F06–F08 direct exact registry comparison because BeautifulSoup unavailable); both candidate suites passed (five plus three), all 17 active pages source-validated, eight release-note tests passed. Both candidate registries, all instructional notebooks/assets, primary reference, dependencies, workflow and existing source/browser regression gates unchanged. No new hosted build/browser verification attempted for documentation-only closure. Next v1.3.07.03 Rutherford detector candidate on request. No deployment, consolidation or handoff.

## v1.3.07.03 — Rutherford Scattering Detector Interactive

Candidate only. Four new detector tests pass (135 SI reference/quadrature comparisons; 56,889 supported combinations and scaling/bounds; independent UI state fixture; exact candidate and untouched notebook/proposal integrity). New hosted browser test covers 16 viewport/theme/zoom cases and same-origin iframe resizing; local launch blocked by missing Chromium executable. No actual rendered/browser acceptance claimed. All 177 inherited protections passed: full local Chapter 3, Rutherford, F05, F09, F10–F11 and Thomson checkers, and F06–F08 exact source/presentation registry comparison due to missing BeautifulSoup. All 17 active pages source-validated; eight release-note tests, existing Rutherford ten signed trajectory/reference/conservation checks, six geometry unit tests and YAML parse passed. No existing gate removed; two additional candidate invocations. No notebook, accepted figure, production asset, CSS, reading metadata or dependency modification. No deployment, consolidation or handoff.

## v1.3.07.03.01 — Rutherford Detector Target Toggle

Candidate refinement only. Two toggle-specific tests passed (exact model/proposal identity, symbol-only native radio order, integrity, all three target responses and deterministic reset); four original detector tests passed. All 177 inherited protection checks, 17 active page source checks, eight release-note tests and workflow YAML validation passed; F06–F08 registry comparisons substituted locally because BeautifulSoup unavailable, existing complete hosted gates retained. New browser test attempted but Chromium executable unavailable; no actual visual verification claimed. Existing notebooks, art, original candidate, CSS and dependencies untouched. Two additive workflow invocations; no integration, deployment, consolidation or handoff. Next v1.3.07.03.02 only on explicit revised candidate approval.

## v1.3.07.03.02 — Rutherford Detector Interactive Acceptance and Integration

Author explicitly approved revised v1.3.07.03.01 including symbol-only toggle and control placement. All 177 inherited protections pass (F06–F08 direct registry checks because BeautifulSoup unavailable). Original F05 presentation/test bytes and both detector and Franck–Hertz candidate test histories retained under exact historical hashes. New 23-file detector registry and exact promotion/original notebook reconstruction pass; source checker validates 17 active pages with zero errors. Original and revised detector tests (4+2), both Franck–Hertz candidate tests (5+3), F05 geometry/provenance (4), beam trajectory (3), Rutherford signed trajectory/reference/conservation suite, six content-box geometry tests, eight release-note tests, Python compilation and workflow YAML parse pass. Positive/negative synthetic rendered fixture passes both F05 and detector rendered checkers; not a real book build. Reading source classification confirms no change in required counts or seven worked examples, optional media blocks 2→3. Static SVG unchanged; authorized native tab layout uses existing intrinsic-fit class, preserving strict content-box sizing/centering/aspect/containment checks. Local browser launch blocked by unavailable Chromium executable; full JupyterBook build unavailable locally (JupyterBook/Docutils absent). Hosted full build, exact rendered figure and native browser tests remain mandatory, including static/interactive/static tab stability, resize, keyboard, responsive themes and zoom. Two additive workflow commands; none removed. No changes to dependencies, production CSS, other notebook content or accepted artwork. No deployment, consolidation or handoff.

## v1.3.07.04 — Moseley Experimental Data Interactive

Candidate only; all 92 source observations and six series counts, exact reported wavelength strings, independent SI conversion and inverse transform, calibrated SVG coordinate functions, alpha-only law guides and their observed-domain endpoints, JS state/selection/reset fixture and deterministic generation/proposal/registry integrity passed (five candidate tests). Five existing Moseley tests including portable patched-environment generation passed. All 177 previous protections passed (F06–F08 exact source/presentation registry verification locally in lieu of unavailable BeautifulSoup), plus all 23 detector acceptance file hashes and exact original notebook reconstruction. 17 active pages checked with zero errors; 8 release-note, 6 content-box geometry, 4 original and 2 revised Rutherford detector, 4 F05 differential, 3 F05 trajectory, 5 original and 3 combined Franck–Hertz candidate tests passed. Exact prior notebooks, accepted Chapter assets, production static, dependencies and Manim bytes unchanged. Candidate browser launch attempted: Chromium executable absent; actual 16 responsive cases, visual rendering, iframe resizing and full JupyterBook build remain hosted requirements (JupyterBook/Docutils not installed locally). Author explicitly authorized removing the exact `test_franck_hertz_interactive.py` invocation from Actions because of a missing-file failure; the original test passed locally and exact unchanged active source is included as a recovery copy, since the detector acceptance registry still protects it. Other gates unchanged and two new candidate gates additive. No deployment, consolidation, handoff or integration.

## v1.3.07.04.01 — Moseley math typography refinement

Original five candidate tests and all three revised tests passed, including immutable model bytes, generated math-mode outlines, unchanged tab proposal, exact preview generation, original UI fixture and revised registry. All 177 inherited protections passed (F06–F08 direct registry comparison locally), 23 detector fingerprints, 17 source pages and eight release-note tests passed. Workflow YAML parsed; two additive revised gates, all previous gates retained, prior Franck–Hertz invocation remains removed. Browser launch attempted but Chromium executable unavailable; actual rendered responsive review and full JupyterBook build remain hosted requirements. Revision only; no changes to notebooks, accepted artwork, prior candidate or production assets. No integration, deployment, consolidation or handoff.

## v1.3.07.04.02 — Moseley Interactive Acceptance and Integration

Author explicitly approved all five criteria and revised math typography. All 200 inherited protection requirements locally passed (F06–F08 direct registry comparisons due to BeautifulSoup absence); new 21-file Moseley registry, exact candidate promotion, prior notebook SHA reconstruction and original F09 presentation/test archives passed. Reversing F09 and F05 reconstructs the exact prior detector/FH notebook, with old helper and checker bytes archived for historical protection. Original five and revised three interactive tests, five Moseley graph tests, four plus two Rutherford detector tests, five plus three Franck–Hertz candidate tests, eight release-note and six content-box geometry tests pass; 17 active source pages checked with zero errors, Python compilation and workflow YAML parsing pass. Reading required counts and seven examples unchanged; optional media blocks 3→4, multimedia words 43→48. Synthetic positive/negative rendered fixture passed both F09 and new integration checker; not an actual book build. Local Chromium unavailable, so native static/interactive/static, exact geometry, keyboard, resize and math label rendering await hosted browser verification. Full JupyterBook build unavailable locally. Two additive workflow commands; no command removed. Hosted run 142304188624 previously halted on missing Franck–Hertz generator before build; separately delivered exact recovery archive should be applied before the present patch if still needed, since the present patch supersedes its history helper. No production CSS, accepted artwork, scientific content, security dependencies or other notebooks modified. No deployment, consolidation or handoff.

## v1.3.07.04.06

Rejected Franck–Hertz interactive candidates removed from active source and mandatory runtime tests; accepted static figures and all other gates retained. Hosted run 142336885150 verified the three prior corrections but stopped at the rejected candidate; full deployment remains pending. Local verification results are recorded in the corrective report.

## v1.3.07.04.07 — Thomson Video Alignment and Browser Failure Aggregation

Hosted run 142345049651 confirmed rejected candidate exclusion and reached the accepted Thomson integrated centering gate. Apply a Thomson-only CSS margin/float override; retain original geometry tolerances and add computed ancestor diagnostics. Aggregate all 20 existing browser invocations with per-suite logs, timing and nonzero final status on any failure. Actual rendered book verification pending.

## v1.3.07.04.08

Hosted run 142351543228: all 20 mandatory browser suites passed, including Thomson integrated alignment and rejected candidate exclusion; Pages deployment successful. Baseline 450.6 s; browser 249.23 s; exact per-suite timings recorded in CHAPTER04_HOSTED_BASELINE_v1.3.07.04.07.json.
Shared preflight preserves original stage order and commands; hosted cache effectiveness and full validation pending.
Local .08 verification: all 12 source commands passed; preflight runner 3/3, browser runner 3/3, release notes 8/8 and lifecycle check passed. Scientific stage stopped at figure reproduction because local Pillow 12.3.0 is below required 13.0.0; no bypass. Rendered stage and hosted caching not verified locally. Exact command comparison retained 12 source, 34 scientific and 13 rendered commands, plus new runner test.
