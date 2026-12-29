# Chapter 4 handoff — ModernPhysics / PHYS 321

## Starting point

Use the author-accepted v1.3.00 full-source milestone plus the documentation-only
v1.3.01 changed-files patch. Check VERSION and the matching CHANGELOG section.
Repository: https://github.com/saturnaxis/ModernPhysics
Book: https://saturnaxis.github.io/ModernPhysics/home.html

Chapter 4 (Structure of the Atom) is the active development chapter:
`Chapter_4/structure-of-the-atom.ipynb`. Read
[CHAPTER04_DEVELOPMENT_MAP.md](CHAPTER04_DEVELOPMENT_MAP.md),
[DESIGN_PRINCIPLES.md](DESIGN_PRINCIPLES.md),
[BASELINE_VALIDATION.md](BASELINE_VALIDATION.md) and the existing
[deployment guide](DEPLOYMENT_AND_CLEANUP.md). Chapter 2 and Preamble/HW_template
are the reference for work and assignment formatting; Chapter 3 is the reference
for accepted visual and interactive integration. Chapter 3's
[development map](CHAPTER03_DEVELOPMENT_MAP.md),
[milestone acceptance](CHAPTER03_MILESTONE_ACCEPTANCE_v1.3.00.md) and
[registry](CHAPTER03_VISUAL_BASELINE.json) are historical records, not active
rewrite targets.

## Working agreement

Use Instant only; divide work into independently verifiable small releases,
with explicit permission before any agentic handoff. Do not deploy, consolidate,
change a protected asset or replace a published Manim scene without the relevant
explicit authorization. Preserve all other chapters and the Preamble. Maintain
the author's scientific voice, junior-level clarity, source attribution and
historical sources. Use narrative scientific writing in solutions, following
Chapter 2 and the PHYS 321 homework template. Retain the nine original Chapter 4
questions once each, scheduling one collaborative question per confirmed class
meeting. Do not add student-facing roadmap or summary material merely to mirror
the developer roadmap.

Use Colab for student Python execution and source notebook downloading; no
Binder or Thebe. Existing JS simulations work independently of a Python kernel.
Keep Manim offline and separate from normal build. Preserve all 51 Chapter 3
fingerprints and every current regression gate; extend tests, do not weaken.
Visuals are static-first, quantitatively calibrated/reproducible, compact and
responsive. Seek asset-specific approval before correcting accepted artwork.
Report author acceptance and successful hosted evidence separately.

## Author scope clarification

Only correct clear typos unless the author explicitly approves a specific
scientific, mathematical, numerical, notation, model or pedagogical change.
The v1.3.02 typo-only candidate supersedes the earlier science-edit candidate;
see [the editorial audit](CHAPTER04_EDITORIAL_AUDIT_v1.3.02.md) for the
exact edits and unapproved findings. Do not treat the original planned scope
below as authorization.

## Current status and next task

v1.3.02 (revised typo-only candidate) and v1.3.03 (worked example narrative
revision) are implemented locally. Start from the accepted v1.3.00 source
and apply the v1.3.01, revised v1.3.02 and v1.3.03 incremental patches in order, followed by v1.3.03.01 (shared word-wrap
control and Python presentation principles), then v1.3.03.02 (argument-aware
wrap and active-button contrast), then v1.3.03.03 (scoped word-wrap
browser regression hotfix; hosted rerun pending).
The prior scientific-edit candidate is not part of the baseline. See the
active development map and cell-specific audit records.

v1.3.04 implements the author-approved allocation (original 1, 3, 6 in class;
2, 4, 5, 7, 8, 9 homework). Apply this patch after v1.3.03.03.
Next: v1.3.05 — Figure, Historical Source and Media Audit. Inventory and
propose changes only; require explicit approval before scientific or visual
modifications. Do not deploy, consolidate or initiate an agentic handoff.

## Acceptance and release mechanics

Use the existing GitHub Actions build/check/deploy workflow. No local build is
required for normal release application. A PR builds/checks only; an authorized
main push can deploy after checks. Only the chapter milestone after author and
hosted acceptance receives an official GitHub Release and exact-commit source
archive. v1.3.01 is a development subrelease, not a release tag. The target
milestone is v1.4.00; its authorization is not implied by this handoff.

## v1.3.05 status

Read-only audit completed locally; see [figure and media audit](CHAPTER04_FIGURE_MEDIA_AUDIT_v1.3.05.md). Apply v1.3.05 after v1.3.04. Next: author review of F03/F04 and proposed Rutherford interactive before implementation. Remote media and hosted acceptance remain pending.

## v1.3.06.01 status

Apply after v1.3.05. Author approved F03/F04 development and self-contained visual assets. Reference model and additive regression implemented; see [model record](CHAPTER04_RUTHERFORD_MODEL_v1.3.06.01.md). Next v1.3.06.02 static artwork candidate, not notebook integration. Hosted acceptance pending.

## v1.3.06.02 status

See [static figure candidates](CHAPTER04_RUTHERFORD_FIGURES_v1.3.06.02.md). F03/F04 generated, not integrated. Obtain explicit visual acceptance before replacement; next interactive development retains 78/2/20 layout.


## v1.3.06.02.01 status

Typography candidates revised, not integrated. Next v1.3.06.02.02 compact contents sidebar and content-width optimization; no sidebar CSS changes in this release.

## v1.3.06.02.02 status

Author accepted all five F03/F04 criteria. Preserve six new fingerprints and the existing 51. Desktop contents optimization implemented; hosted rendering pending. Next v1.3.06.03 interactive candidate with 78/2/20 layout.

## v1.3.06.03

Standalone candidate at `Design/candidates/rutherford/rutherford-interactive.html`; author visual acceptance and browser verification pending. Next v1.3.06.04 integration only after approval.

## v1.3.06.04 integration

Author explicitly approved all six interactive criteria: graph proportions/right-side controls; trajectory geometry/context; typography/arrows/labels; impact parameter and energy controls; readouts/reset; responsive behavior and light/dark appearance. No revisions. F03 standalone and F04 static-first native tab-set integrated; accepted SVG and HTML copied byte-for-byte. Existing 57 hashes retained; five additional file hashes and two presentation-block hashes. Source checks and 90 JS/Python cases passed; 12 standalone Chromium cases passed via set_content (viewport contraction, not actual browser zoom). Full JupyterBook build, rendered tabs, iframe resizing and hosted regression matrix pending; loopback HTTP blocked locally, JupyterBook unavailable. Intermediate word-wrap archives absent from reconstructed baseline. Next v1.3.06.05 differential scattering geometry after hosted review.

## Planned book-wide reading-time banner (author requested)

Schedule v1.3.06.04.01 as a documentation/source audit and port of the IntroPhysics reading-time banner before F05 development, subject to hosted Rutherford review. Obtain the current IntroPhysics source and inspect its estimator, metadata, markup, CSS, icons and regression tests before implementation. Reuse the existing methodology and visual design; do not invent estimates or change the algorithm without author approval. Display Before class (required conceptual reading), Worked examples (separate study time and example count), and chapter-specific Last revised date below each instructional chapter title. Exclude homework and in-class problem completion from conceptual reading estimates; verify against the source methodology and flag discrepancies. Preserve accurate revision dates for unchanged chapters; do not substitute build dates. Audit all instructional chapters, including accepted Chapters 1–3, allowing only the explicitly requested banner addition, with no changes to protected figure blocks, assets, scientific content or existing gates. Verify desktop/mobile, light/dark, keyboard/accessibility, counts, estimation reproducibility and rendered placement. Split implementation and hosted acceptance into further subreleases if needed. Retain all 64 fingerprints and existing responsive tests. No deployment or consolidation without authorization. F05 and later roadmap identifiers remain unchanged.

## v1.3.06.04.01 status

Book-wide reading metadata implemented; source and parse-only publication validation passed; hosted executed build and browser acceptance pending. See READING_METADATA_GUIDE.md and BASELINE_VALIDATION.md. Next v1.3.06.04.02 Rutherford viewport optimization, per author request and development map. No deployment, consolidation or agentic handoff without authorization.

## v1.3.06.04.02 status

The revised Rutherford viewport candidate is prepared, with full-domain geometry verification and original-model identity. Await specific author acceptance before v1.3.06.04.03 integration. See CHAPTER04_RUTHERFORD_VIEWPORT_v1.3.06.04.02.md and CHAPTER04_RUTHERFORD_VIEWPORT_CANDIDATE.json. The integrated interactive, F03/F04, reading banner, notebooks and accepted hashes are unchanged. Hosted browser verification remains required.

## v1.3.06.04.02.01 status

Typography candidate implemented in response to author feedback. Review the latest standalone HTML and SVG-based comparison. See CHAPTER04_RUTHERFORD_TYPOGRAPHY_v1.3.06.04.02.01.md and CHAPTER04_RUTHERFORD_TYPOGRAPHY_CANDIDATE.json. No accepted assets or active interactive changed; next v1.3.06.04.03 integration only after author acceptance. Hosted browser verification remains required.

## v1.3.06.04.02.02 status

The author confirmed the text refinement and requested matching linewidth and markerscale. Latest candidate v1.3.06.04.02.02 is prepared and fingerprinted separately. See CHAPTER04_RUTHERFORD_LINEWEIGHT_v1.3.06.04.02.02.md and CHAPTER04_RUTHERFORD_LINEWEIGHT_CANDIDATE.json. Await acceptance before v1.3.06.04.03 promotes only the latest candidate; no active interactive or accepted figure was modified. Browser verification remains required.

## v1.3.06.04.03 status

Final Rutherford candidate accepted by author and promoted byte-for-byte to existing active HTML. See CHAPTER04_RUTHERFORD_FINAL_ACCEPTANCE_v1.3.06.04.03.md and CHAPTER04_RUTHERFORD_BASELINE.json. Historical approval and unaffected hashes retained; 65 total protection checks. No notebook, F03/F04, model, reading banner or other changes. Hosted executed build and browser verification pending; next v1.3.06.05 differential scattering geometry after appropriate verification. No deployment, consolidation or agentic handoff.

## v1.3.06.05 differential scattering geometry

Candidate SVG/PNG and reproduction source prepared; see CHAPTER04_F05_CANDIDATE_v1.3.06.05.md. Existing fraction-scattered-fig is unchanged. Candidate acceptance and hosted Rutherford verification remain pending; do not integrate or move protected fingerprints until explicitly approved. Next v1.3.06.05.01 candidate integration following author acceptance, then v1.3.06.06 Bohr orbital and energy diagrams.

## v1.3.06.05.01 F05 beam trajectory refinement

All four previous F05 criteria explicitly approved. Requested example trajectory from beam implemented in versioned candidate only; see CHAPTER04_F05_TRAJECTORY_v1.3.06.05.01.md. Await revised trajectory acceptance before v1.3.06.05.02 integration, preserving all 65 prior checks and hosted gate requirements.

## v1.3.06.05.02 F05 acceptance and integration

Author approved revised example trajectory and authorized integration. Exact accepted SVG promoted, 15 F05 checks additive to 65 previous. Original figure label, reference, surrounding science, other accepted figures and reading-banner infrastructure unchanged. See CHAPTER04_F05_FINAL_ACCEPTANCE_v1.3.06.05.02.md. Hosted verification pending. Next v1.3.06.06 Bohr orbital and energy diagrams, candidate-only pending approval.

## v1.3.06.06 Bohr orbital and energy diagrams

Two candidate panels prepared (scale-true Bohr radii and linearly calibrated energy levels), source generator and separate candidate registry. See CHAPTER04_F06_CANDIDATE_v1.3.06.06.md. Original figures remain integrated; all 80 protection checks and notebook content retained. Obtain explicit acceptance before F06 integration, then proceed to F07. Hosted verification remains required.

## v1.3.06.06.01 F06 acceptance and integration

All four author approvals recorded; exact accepted SVGs integrated as native complementary tabs with Fig. 4.6 label and shared caption/credit. 13 new checks additive to 80 prior. See CHAPTER04_F06_FINAL_ACCEPTANCE_v1.3.06.06.01.md. Hosted execution/browser verification pending. Continue with v1.3.06.07 hydrogen spectra candidates, no unapproved integration.

## v1.3.06.07 hydrogen spectra

Two F07 candidates prepared (calculated visible Balmer spectrum and schematic Lyman/Balmer/Paschen transitions); original HyperPhysics illustration and experimental caption retained. See CHAPTER04_F07_CANDIDATE_v1.3.06.07.md. Await explicit acceptance before integration; preserve all 93 checks and hosted gate requirements. Next F07 acceptance/integration then characteristic X-rays.

## v1.3.06.07.01 logarithmic energy-level refinement

Three prior criteria accepted; transition spacing revision requested. Logarithmic binding-energy candidate generated separately; original spectrum and schematic retained. See CHAPTER04_F07_LOG_CANDIDATE_v1.3.06.07.01.md. Obtain final transition approval before integration v1.3.06.07.02; no deployment or handoff.

## v1.3.06.07.02 F07 acceptance and integration

All four author approvals recorded. Exact accepted SVGs and original experimental GIF in native Fig. 4.7 tabs; original caption context and credit retained. See Design/CHAPTER04_F07_FINAL_ACCEPTANCE_v1.3.06.07.02.md and CHAPTER04_F07_ACCEPTED_BASELINE.json. Historical candidate tests retained using preintegration source fixture; active source/rendered/browser gates added. Hosted verification pending. Next v1.3.06.08 characteristic X-ray transitions.


## Current status: v1.3.07 media development planning

Use the locally implemented v1.3.06.10.01 plus v1.3.07 documentation patch as baseline. All eleven figure entries have completed the artwork acceptance/integration cycle; hosted evidence not yet supplied for latest integration. The author approved seven media developments after the deployed-page audit, not their future candidate outputs. Follow [the media plan](CHAPTER04_MEDIA_DEVELOPMENT_PLAN_v1.3.07.md) and latest [development map](CHAPTER04_DEVELOPMENT_MAP.md). Next v1.3.07.01: existing Thomson video standardization candidate only; verify video and reuse native presentation before author review. The seven candidate/acceptance pairs are explicitly listed in the media plan. Retain 166 protections (and add future protections), preserve historical presentation proofs when authorized tab extensions are accepted, keep all strict CI/security gates, local Franck–Hertz PDF, scientific content and existing assets. No deployment, consolidation, or agentic handoff authorized.
