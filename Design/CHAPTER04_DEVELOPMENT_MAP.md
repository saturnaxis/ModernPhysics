# Chapter 4 development map — Structure of the Atom

## v1.4.00 — Chapter 4 consolidated

The instructional work closed at [v1.3.08](CHAPTER04_FINAL_ACCEPTANCE_v1.3.08.md). [Final isolated acceptance](MILESTONE_ACCEPTANCE_v1.3.11.03.md) passed with three temporary security exceptions. The v1.4.00 commit repeats the complete validation on its own source. Its Actions result is the authoritative disposition of the consolidated tree.

Earlier roadmaps below are historical. Continue from the [Chapter 5 handoff](CHAPTER05_HANDOFF.md). Branch cleanup, workflow simplification, preview redesign and production publication remain separate from consolidation.

## Active roadmap — final publication integration (2026-12-31)

**Author direction:** complete infrastructure in fewer than three further releases; no new preparation-only subreleases, frameworks or remote rehearsals. The normal Chapter 4 development experience is a validated preview, not a production promotion. Production instructional bytes change only at an explicitly approved chapter milestone. This section supersedes earlier open-ended infrastructure roadmaps, not their accepted technical evidence or instructional decisions.

### Accepted baseline and actual remaining gap

- Main remains `f9a4871382b4b6a93485c6f2b88296ebc3e2486d`; production Pages workflow 470545807 is manually disabled. Journal remains pending at `2be75fcf6f0c4a3a91407bb802152fc42fe76b7e`. Preserve all 16 accepted infrastructure gates, five exact protected rehearsal tags, four exact rehearsal branch heads, all 80 comprehensive invocations and accepted instructional fingerprints. A14 transport acceptance is closed (52999138670 / 18344415802; consolidation 52999841524 / 18344356714); no repeat.
- PR #15 source `cc28320c9896ed1e7736efb92a0b63539a60ebdd` and runs 53003461804 / 53003461590 were author-approved. Partial .07.02 checkpoint `f75fa86061d2a9bb8705690117fc3c20dc861c5c` passed hosted jobs 53004593031 and 53004593103. It is **not** a complete activation candidate: coordinator uses abstract adapters; executor and publisher remain disabled; local intent/outcome files alone are not durable custody. Do not label this checkpoint a completed release.
- Keep the exact preparation evidence 18345151105 (run 53000859113, source 5e37c987136f6b2a6967be1532aca73b2489bc10); archive SHA-256 a3d97a708eec6c61153d880fc429c12b63329e61a7fdc74f2b0074ea6872ec30, child 6c9338af7418d390f048571250e0ae8d40d851a7, annotated tag b594cc607daf8dcc2b6dfc8efc6a11590e9e54a2, bundle 4b99d5efc59bf41a2236772cbdca9ce9e8ec9debaeae91fa5c907247a7139a90, independent anchor 148d6c24051f10b2e7aa90d8a610fd55b73e2f4623763ec603d79ac33f425cf1. Never regenerate it. Artifact metadata checked unexpired (expires 2027-03-31); preserve independent bytes and run history. If unavailable, stop rather than create a replacement.
- PR #16 is development trigger integration, not publication approval. Its historical accepted assembly source 061a4d1420eed61aa95973fa74c3499190e2e5bc / run 52993670564 / artifact 18342555957 is not the current chapter04-validation head. One final comprehensive candidate from the exact integrated development head is required; historical artifacts are rehearsal inputs only.

### Two-release completion boundary

| Release | Deliverable and exit criterion |
|---|---|
| **v1.3.07.07.19.07.02 — Complete Activation Integration (finish existing release)** | Complete concrete adapters and inactive trusted workflow entry points in PR #15 in one candidate, not another preparation release. Authenticate administrator authorization against the exact workflow/run/ref/actor and protected approval, recover pinned objects, store independently anchored create-only intent before the one leased atomic write, then classify and durably retain authenticated outcomes/readback. Reuse the existing journal, transport, retention, evidence reader and artifact tooling. For publication, atomically append the pending snapshot to the expected remote head, verify the exact native Pages archive, durably bind the intent and attempt before submission, submit through the supported native Pages mechanism, retain an authenticated receipt and reconcile only a uniquely associated terminal native/generic deployment result. Do not assume a generic deployment accepts a custom payload; establish the actual supported association and reject ambiguity rather than synthesize it. Handle crash/ambiguous readback without replay; recover on a fresh runner from independent custody. Route both preview and explicit milestone through the same serialized coordinator; preview preserves all 325 historical production fingerprints, milestone verifies a new comprehensive production baseline and records it in the journal without bypassing the pending-state gate. Preserve job context `build` required by ruleset 30851657 and read-only PR validation; no routine main-push deployment, no unrelated direct Pages deployment. Exercise the actual adapters and executable workflow paths using mocked API responses and disposable local Git, positive and negative cases. Run consolidated retained targeted suites (55 prior plus five checkpoint tests and additive adapter tests), exact-object recovery, and all prior installation regressions; all 80 invocations remain required for a final source candidate. Host acceptance of the complete **inactive** candidate and record precise administrative settings and any real external blockers together. |
| **v1.3.07.07.19.08 — Authorized Installation and Preview Acceptance** | Only after explicit author approval of the entire .07.02 candidate, verify exact PR #15 and #16 heads/bases, disabled production, protections and accepted identities; install through approved PRs (no unapproved merge). Integrate PR #16 without reverting trusted main policy or importing obsolete rehearsal workflows. Build exact resulting chapter04-validation head once with all 80 invocations, artifact digest and canonical provenance. Separately request approval for the exact pinned disposition transaction and protected workflow permissions; one atomic execution and independently retained fresh-client outcome, no retry. Separately request explicit preview publication approval for the exact candidate; trusted publisher verifies current head, complete evidence, native outcome, journal and retained custody; independently verify live preview links, media, Colab, all 325 unchanged production fingerprints and exact preview inventory. If ambiguous, quarantine rather than replay. Acceptance closes infrastructure and returns immediately to Chapter 4 instructional development. Production is not updated in this release. |

At most two infrastructure releases remain, including completion of the already-open .07.02. Fix integration defects within the same unaccepted candidate, not a new release per test or diagnosis. A blocker requiring administrative action or a real API capability must be reported as such; never claim acceptance to meet the schedule. The subsequent Chapter 4 instructional work, final content/security verification (v1.3.08), and separately approved v1.4.00 production milestone are content milestones, not additional infrastructure releases. Do not execute live disposition, enable production, deploy, or merge on the basis of this map.

### Workflow approach and consolidation

- Keep one comprehensive development preview entry point, `preview-fast-track.yml` (475177135, read-only), using the existing 80-command manifests, caching, exact source and artifact round-trip; avoid rebuilding unchanged JupyterBook for infrastructure-only checks. `focused-development.yml` remains manually disabled: its planner configuration and manual focused-validation capability are retained, not a second automatic publication path. The permanent chapter04-validation branch receives PR #16 only after approval.
- Keep `pages.yml` (470545807) and its required `build` context for PR validation and eventual separately authorized milestone policy; do not enable it now. Keep trusted publisher inactive and default-branch-only; finish one protected live executor and one trusted publisher (including reconciliation/recovery paths) instead of more one-off workflows. Share the publication concurrency group.
- Keep trusted-bootstrap-evidence temporarily for authoritative refresh before disposition, and trusted-retention-recovery for independent historical recovery until its supported replacement is accepted. Retire bootstrap-specific entry points after confirmed disposition and readback. Preserve historical runs, objects, exact refs, test scripts and evidence; workflow-file cleanup does not authorize deleting any artifact, ref, ruleset or journal bytes.
- PR #15 cleanup: consolidate prior installation test invocations into the live-preview-rehearsal workflow, retain all 60 checkpoint targeted tests and real pinned-object recovery in the same read-only hosted run. Remove obsolete bootstrap abandonment/resolution/operational wrappers, historical installation wrapper, disposition preparation (do not regenerate), executor-candidate duplicate, closed protected atomic dispatch and write-capable retention rehearsal. Preserve the latter's exact historical YAML as a non-executable test fixture and retain its original ordering/credential assertions plus active retirement assertions. No historical test is silently discarded.
- PR #16 cleanup: remove the spent snapshot-bootstrap, native-artifact-rehearsal and write-capable trusted-retention-rehearsal entry points. Keep the read-only preview trigger and its exact comprehensive validations; the legacy Pages file on development is not the production installation authority. Do not copy its older production push policy into main.
- After accepted installation, routine author review is development push → comprehensive exact artifact → trusted serialized preview publication → authenticated reconciliation and custody. Production changes only through the separate, explicit milestone transaction. Retire the remaining bootstrap-only acceptance entry points once their evidence is no longer needed operationally. No new infrastructure scope unless an actual required gate fails.

This development review-branch cleanup intentionally skips another unchanged-source comprehensive rebuild. Its new commit is not publication-eligible; accept the exact resulting chapter04-validation head after authorized PR integration via one normal 80-invocation preview build, never reuse the old source receipt for the new head.

## Active roadmap — preview-first reset (2026-12-30)

**Author direction:** expedite the usable development preview; stop expanding the production
transaction system as a prerequisite for ordinary Chapter 4 review. Author-approved policy, following the IntroPhysics
milestone-only production promotion pattern: keep production instructional content and public
VERSION unchanged until Chapter 4 milestone v1.4.00. Routine author review belongs to development,
not main; a separately approved infrastructure-only main installation is an exception only if
strictly necessary for the trusted publisher, never a content promotion. This section is the
current execution order and supersedes the serial infrastructure roadmap below, not its
historical evidence or safety requirements. This is planning, not publication or resolution
authorization. No automatic agentic handoff.

### Current baseline and why the schedule slipped

- Installed main: `a42408a51025cc89f7e0b27336cf4ae2128bb510` (PR #12).
  Development before this documentation update: `d0665f116bd52584182db6ae944d554b12b8b874`.
  These branches have diverged (49 development-only and 22 main-only commits at inspection;
  merge base `af6841227f96de57984c25511c2f72a4aa67c3b1`).
  Main is not the complete Chapter 4 development source. Never build a preview of main
  and represent it as the current development chapter, nor blindly overwrite either branch.
- PR #13, `e8b015f1bf154cf869952bbf429d099c348a1401`: hosted executable run
  52891261554 passed 63 inherited + 17 operational tests; read-only custody/recovery run
  52891261757 succeeded. Comprehensive PR run 52891556192 was in progress at inspection.
  The production workflow was active for PR validation; it must be disabled and main
  push/deployment activity checked before any future authorized main installation.
  Do not edit, rerun or merge this PR as part of roadmap revision.
- The protected `pages-snapshots` journal remains pending at
  `2be75fcf6f0c4a3a91407bb802152fc42fe76b7e`. Original historical production pin,
  approved evidence 52883964773 / artifact 18296930403 / SHA-256
  `e688e620cbe2bb978bb866043d41505e70cd0f7780ca17de6a0e31ea23b922e1`,
  exact 325-file verification, permanent rehearsal tags and all fifteen accepted
  infrastructure gates remain protected. No retroactive committed outcome.
- IntroPhysics v1.4.00.04 already demonstrated a simpler steady-state pattern:
  exact-source focused build/artifact, trusted main-only publisher, retained production
  comparison outside /preview/, shared publication serialization, failed-build isolation
  and comprehensive promotion. Its synchronized preview/publisher 52863071867/52863349760
  verified all 27 production root fingerprints; this is a design reference, not
  evidence for ModernPhysics or permission to transplant its 27-entry inventory.
  ModernPhysics has spent substantially more time on a pending bootstrap and an
  experimental transaction system rather than the development HTML build itself.

### Shortest safe critical path

| Order | Work package | Exit gate |
|---|---|---|
| 1 — now | Finish the already-running PR #13; one consolidated read-only acceptance. | Exact candidate/source, all 80 executable tests and 80 comprehensive invocations, custody and isolation verified. No new subrelease for every individual diagnostic; defer installation unless needed for the chosen preview workflow; any infrastructure-only installation requires separate explicit approval with production disabled. |
| 2 — v1.3.07.07.18 | **Preview build first (non-publishing).** Reuse the existing focused-development planner, isolated JupyterBook build, Thebe cleanup, rendered/source/science checks, candidate packaging, noindex/provenance and exact-artifact round-trip. Audit current development workflow and choose a bounded read-only build trigger; retire/gate one-time native/bootstrap rehearsal jobs from routine development only after scope approval. Use the current approved Chapter 4 development tree, not main. If using a separate review branch, validate branch identity and never treat its artifact as the authorized publisher input until the trusted allowlist is explicitly reconciled. | One successful exact-source integrated build; first build use comprehensive 12 source + 35 scientific + 13 rendered + 20 browser invocations (80 total). Downloadable HTML preview labeled with tested commit and version; verify inventory/ZIP digest, native media, controls, links and Colab targets. No Pages write permissions, no protected ref write, no production changes. |
| 3 — same work package | **Resume Chapter 4 author review** from the validated HTML artifact rather than waiting for a public preview URL. Reuse accepted IntroPhysics development pattern and conservative focused selection for later bounded revisions. | Scoped changes have relevant required checks, exact provenance and actual author review. Unknown/shared/deleted or broader changes fall back to comprehensive. Full 80-invocation suite remains mandatory for promotion; no certification reuse. |
| 4 — v1.3.07.07.19 (parallel, not a blocker to 2–3) | **Same-site preview activation**: compare existing publisher against the accepted IntroPhysics architecture, choose the smallest maintainable integration, reconcile only the trusted publisher infrastructure necessary for preview operation with exact expected heads and protected source/asset comparison. Defer instructional branch reconciliation/promotion to the milestone. Complete remaining A14 operational gates once, in one consolidated separately authorized rehearsal/acceptance rather than a serial sequence of speculative subreleases. | Independent administrative custody of exact objects/anchors, protected-reference/atomic transport evidence and safe ambiguous-write disposition; separately authorized live pending-journal resolution with appendix/expected-head/no fabricated outcome; trusted default-branch publisher with shared lock, complete production byte preservation and failed/stale-preview rejection; real authenticated submission/receipt/status contract and authoritative retention verified. |
| 5 — first public preview | Only after step 4, explicitly authorize one combined-site preview deployment under the trusted publisher. | Exact 325 historical production file bytes outside /preview/ preserved; preview provenance equals tested source; production and preview live smoke, durable retention and outcome readback succeed. Never deploy a preview-only artifact to the production Pages endpoint. |

**Accepted milestone-only production rule:** no routine main-source instructional updates, production root content changes, release tags or full-site production rebuilds on development changes. A same-site preview publisher necessarily deploys a combined site, but must reuse the exact retained production bytes unchanged; it is not a production content promotion. At v1.4.00, complete all final chapter/security gates, comprehensive exact-source promotion PR, explicit author approval, protected merge and verified production update; synchronize development afterward. No intermediate production promotion for individual media or review iterations.

**Two separate definitions of done:** the preview *build* (downloadable rendered HTML) has
no dependency on live journal resolution; a public same-site preview
(`https://saturnaxis.github.io/ModernPhysics/preview/home.html`) does. The latter is not
currently active or authorized. If a browser-accessible URL is urgently required while
the same-site gate remains blocked, an independently isolated preview host/repository
could be proposed for explicit author approval; do not create one, move content, change
the previously agreed same-repository scope or use it to bypass existing production
requirements. Do not expose unapproved instructional or assessment material.

### Scope freeze and operating rules

- Keep all fifteen accepted gates, original evidence/digests and retention protections,
  325-file baseline, 80 comprehensive invocations, protected assets and all 63
  previously accepted executable tests; retain the 17 PR #13 additions as candidate
  tests until formal acceptance. Do not make reduced focused validation promotion eligible.
- Stop creating speculative hardening releases for successful read-only checks. Batch
  tightly related issues into a single bounded candidate; only a concrete observed
  failure that prevents the current exit gate justifies a narrow correction.
- No repeated historical artifact retrieval/pagination/lifecycle investigations without
  an actual new rejection or changed evidence. Existing accepted gates continue to
  execute; record acceptance once against exact code and authenticated evidence.
- Reuse existing build caches and manifests; no rendered HTML reuse across mismatched
  source identities. Time build vs validation vs administrative waiting separately.
  IntroPhysics measured warm build 40 s, job 104 s; ModernPhysics previously measured
  routine non-build validation at 128 s and comprehensive at roughly 366–462 s.
  These are historical observations, not new performance guarantees.
- No new production release, development certificate mechanism, custom transaction
  platform, workflow activation, permanent reference, main change, journal resolution,
  deployment or milestone promotion authorized by this planning entry. Keep
  `LIVE_ENABLED=False` and all publication switches off until separate explicit approval.
- Public VERSION unchanged. Return to the media/Chapter 4 acceptance sequence:
  optional Gustav Hertz historical resource only on explicit author decision, then
  v1.3.08 final chapter/security/hosted verification and v1.4.00 milestone only after
  separate authorization.

**Next requested implementation:** v1.3.07.07.18 — Preview Build Fast Track.
A read-only exact-source candidate build is the deliverable, not another custody or
publication infrastructure iteration. A14 is retained as a parallel, tightly bounded
publication prerequisite, not waived.

## Author-approved scope (v1.3.02 revised candidate)

Only clear typos are corrected in v1.3.02. Scientific, notation, equation,
numerical, model and pedagogical proposals below are **review-only** pending
explicit author approval of each proposed change. See the [cell-specific
typo record and pending scientific findings](CHAPTER04_EDITORIAL_AUDIT_v1.3.02.md).
The earlier scientific-edit candidate is superseded and must not be applied.

## Baseline and scope

Start from the author-accepted v1.3.00 full-source milestone; v1.3.01 is the
documentation-only initiation. Chapter 4 is the fourth chapter in the Introduction
part, active in `_toc.yml`: `Chapter_4/structure-of-the-atom.ipynb`.
Target milestone: v1.4.00, only after hosted validation and author acceptance.
Follow [DESIGN_PRINCIPLES.md](DESIGN_PRINCIPLES.md) and the
[Chapter 4 handoff](CHAPTER04_HANDOFF.md). Chapter 2 and Preamble/HW_template
remain the canonical instructional formatting references; Chapter 3 is the
accepted example of interactive/figure/Manim infrastructure. Keep Chapter 3's
acceptance records and 51-entry preservation registry unchanged.
This roadmap is a read-only inventory and proposal, not authorization to change
accepted figures or a claim that scientific review or hosted validation is complete.

## Source inventory (v1.3.00)

25 cells (20 Markdown, 5 code), seven worked exercise directives, nine original
homework problems in one section, no separate in-class section. Five code cells
have stored text outputs, no stored error outputs or inline Python-generated
figures. All four external figure URLs are unverified in this local review.
One raw YouTube iframe (cell 0, JUJPyQtoB5E); no Chapter 4 JavaScript simulation,
Manim scene or video/poster pair identified. All five local GIF files are
single-frame images, not animations. Preserve the original source, including
unused local assets and history, pending explicit authorization.

| Cell (zero-based) | Existing material | Revision focus |
|---|---|---|
| 0 | Thomson and Rutherford, video | Copyedit; verify historical wording and video embedding |
| 1 | Elastic collision example; multiple scattering; gold density | Correct maximum angle reasoning, sign conventions, RMS vs mean and density expression |
| 2 | Rutherford model, impact parameter and cross section | Check angular momentum/time substitution, notation, model regime |
| 3–4 | Fraction at or above 90 degrees; Python check | Correct substitution, verify units and result |
| 5–7 | Differential scattering; fraction per detector area; Python check | Clarify derivative sign, area/differential cross section, measurement comparison |
| 8–11 | Classical model, orbital velocity example and Python check, bound energy and radiation | Verify radius approximation, units, classical collapse estimate and model limitations |
| 12 | Bohr assumptions, energies, hydrogen series and fine structure constant | Correct squared velocity expression; qualify absorption, lifetime, ionization and orbital model |
| 13–14 | Paschen endpoints example and Python check | Fix reciprocal wording and exponent; distinguish wavenumber and wavelength extrema |
| 15 | Correspondence principle | Check large-n adjacent transition limit; distinguish paraphrase from verified quotation |
| 16–18 | Reduced mass, isotope example and Python check | Fix R_H exponent and symbolic mass factors; verify nuclear masses, vacuum wavelengths |
| 19–20 | Hydrogen-like ions and Bohr limitations | Check Z scaling, domains, fine structure wording |
| 21–22 | Characteristic X-rays, Moseley and L-series example | Clarify screening, atomic number vs atomic weight/mass number, shell notation |
| 23 | Franck–Hertz apparatus and current curve | Clarify excitation threshold, elastic recoil, retarding/contact potentials; credit original data |
| 24 | Nine homework questions | Separate in-class and homework; audit solvability and preserve data |

### Worked examples (retain all seven)

| Source cell | Topic | Existing Python check |
|---|---|---|
| 1 | Maximum elastic lab scattering angle for alpha particle on electron | None |
| 3 | Gold foil fraction at angles at least 90 degrees | 4 (stored 4.0e-05) |
| 6 | Gold foil scattering per square millimetre at 45 degrees | 7 (3.15e-07) |
| 9 | Nonrelativistic orbital speed estimate | 10 (2.25e6 m/s, 7.51e-03 c) |
| 13 | Paschen wavelength endpoints | 14 (1875, 820 nm) |
| 17 | H, D, T H-alpha isotope wavelengths | 18 (656.47, 656.29, 656.23 nm) |
| 22 | Moseley's L-alpha equation and L series | None; retain label Moseley_ex |

Stored outputs are evidence of existing content, not newly validated results.
Develop the seven examples in the Chapter 2/PHYS 321 narrative style:
Introduction, Methodology, Results and Discussion, Conclusion; symbolic
derivation before numerical evaluation, units, model limitations, coherent
scientific prose and useful Python checks. Preserve existing problem inputs.
Any corrected numerical result must agree with the independent verification.

### Figure and media inventory

All figure entries use figure-md; retain identifiers and captions as baseline.
Review legibility, original attribution, alt text, intrinsic aspect ratio,
light/dark rendering, numbering and references before author approval.

| Cell | Figure label | Existing source / provenance |
|---|---|---|
| 1 | collision-fig | particle_collision.png (1209x603) |
| 1 | momentum-exchange-fig | momentum_exchange.png (489x341) |
| 2 | alpha-scattering-fig | alpha_scattering.gif (598x298; Hyperphysics) |
| 2 | impact-parameter-fig | impact_parameter.gif (512x185; Hyperphysics) |
| 5 | fraction-scattered-fig | particle_deflection.png (959x717; Thornton & Rex) |
| 12 | hydrogen-energy-fig | hydrogen_energy_levels.gif (598x275; Hyperphysics) |
| 12 | hydrogen-spectrum-fig | hydrogen_spectrum.gif (630x605; Hyperphysics) |
| 21 | xray-transition-fig | OpenStax remote image |
| 21 | moseley-experiment-fig | OpenStax remote image |
| 23 | Franck-Hertz-fig | Wikimedia remote FranckHertzHgTube.jpg |
| 23 | FH-voltage-fig | Wikimedia remote Franck-Hertz_en.svg raster rendition |

Additional local assets: Rutherford_scattering.gif (598x245, single frame)
and Bohr_1913.pdf (historical source), neither referenced by filename in active
notebook source. Preserve both. Verify the existing remote Bohr paper link;
consider linking the local historical PDF after confirming its contents and
rights. Audit the existing YouTube video and its responsiveness; retain the
video if relevant and available. Do not fetch or replace historical artwork
merely to achieve a uniform appearance. Audit external image availability,
license/creator credits, permanence and meaningful alternative text; use local
authorized provenance-preserving copies or original reproducible alternatives
only when justified and approved.

### Preliminary scientific review targets

These are source-level findings, not completed revisions. Verify numerical
values and historical claims against primary/reference material during the
appropriate implementation stage.

- Cell 1: the head-on momentum transfer does not occur perpendicular to the
  incoming momentum. Under the stated nonrelativistic two-body elastic
  assumptions with projectile mass m greater than stationary target mass M,
  the maximum lab angle is arcsin(M/m); the existing 2M/m estimate is a loose
  bound, not the exact maximum. Preserve the conclusion that electron
  scattering cannot explain backward alpha scattering. Distinguish RMS angular
  spread from signed mean, and use number density N_A times density divided by
  molar mass (atoms, not molecules).
- Cells 2–7: check the intermediate dt/dphi substitution, Coulomb energy and
  charge factors (cell 3 numerical substitution), integrated versus
  differential cross section, correct sign/units and thin-target single
  scattering regime; no unqualified extrapolation to zero scattering angle.
  Check the experimental comparison and supplied uncertainty evidence.
- Cells 8–12: distinguish orbital-model radius from measured atomic size,
  qualify the classical collapse timescale and neglect of recoil; the squared
  quantum velocity in cell 12 should be proportional to 1/r^2, not r^2.
  Clarify initial populations, transition direction and variable lifetimes.
- Cells 13–18: correct Paschen reciprocal arguments and the 820 nm metre
  exponent (8.20e-7 m); verify adjacent-transition correspondence as n grows.
  Cell 16's R_H order should be 10^7 m^-1, and the isotope factors in cell 17
  must be 1/(1+m_e/M), not m_e/M. Check reduced mass for relative motion,
  nuclear masses and precision (vacuum wavelengths).
- Cells 19–23: verify hydrogen-like applicability and Z dependence; fix
  sentence fragments about fine structure; distinguish Moseley screening
  approximation and real many-electron lines/selection rules. For Franck–Hertz
  distinguish experimentally accessible excitation, elastic recoil, electron
  encounters with successive atoms, retarding voltage and current minima.
- Copyediting examples: "By the end to", "dat", "targe", "Gieger", "ias",
  "ws", "Athough", "wer", "What where"; maintain authorial voice. Verify
  historical attribution, dates and quotations; no unnecessary content additions.

### Assignment inventory and proposed allocation

Original IDs are stable for audit purposes, not final student numbering.
Do not discard, duplicate or silently change numerical inputs. Confirm the
actual PHYS 321 Chapter 4 meeting count against the current syllabus before
final allocation; a calendar is not present in this milestone. One coherent
collaborative problem per scheduled meeting. If two meetings, candidate
in-class originals 1 and 3; if a third is scheduled, consider original 6.
All others remain homework; author can revise the selection. No public
homework solutions.

| Original | Topic | Solvability review |
|---|---|---|
| 1 | Impact parameter for 7.7 MeV at 1 and 90 degrees | Define units and Coulomb assumptions |
| 2 | Electrostatic vs gravitational force | Specify constants and magnitude comparison |
| 3 | Hydrogen absorption at 410 nm | Clarify rounding and discrete initial/final levels |
| 4 | n=3 orbital revolutions before decay | Keep stated lifetime; distinguish Bohr estimate from literal orbit |
| 5 | Reduced-mass Rydberg constants for He, K, U ions | Specify isotope/nuclear masses; do not confuse R with Z^2R |
| 6 | Moseley predicted L-alpha wavelengths Z=43,61,75 | Retain cross-reference Moseley_ex and screening assumptions |
| 7 | He/Li K-alpha and K-beta | Clarify whether simplified hypothetical screening model or real accessible transitions |
| 8 | Mg/Fe K-alpha and L-alpha | Clarify rest wavelengths, model scope and screening |
| 9 | 8 MeV gold foil angular fractions and ratio | Check finite-angle integration, small-angle approximations and normalization |

## Proposed release sequence

| Release | Work package and acceptance gate | Status |
|---|---|---|
| v1.3.01 | Read-only inventory; handoff, roadmap, documentation and baseline reference cleanup; preservation/source tests | Documentation prepared |
| v1.3.02 | Clear typographical corrections only; cell-index record and separate unapproved scientific findings | Implemented locally; hosted pending |
| v1.3.03 | Seven worked examples in prior-chapter narrative style; preserve existing mathematics/results/checks and labels | Implemented locally; hosted pending |
| v1.3.03.01 | Shared Python code word-wrap control and concise calculator/design rules | Implemented locally; hosted pending |
| v1.3.03.02 | Argument-aware wrapping and active-button contrast matching IntroPhysics v1.2.10.06.04 | Implemented locally; hosted pending |
| v1.3.03.03 | Scoped word-wrap browser regression hotfix after run 141512944844 | Implemented locally; hosted rerun pending |
| v1.3.04 | Nine original questions separated into scheduled in-class and homework; formatting; author-approved allocation | Implemented locally |
| v1.3.05 | Figure, historical source and media audit; preview justified corrections; author-specific permission before asset changes | Audited locally; proposals pending author approval |
| v1.3.06 | Rutherford scattering interactive and model tests; evaluate further interactive candidates below in independent subreleases | Planned |
| v1.3.07 | Author-approved media planning; seven separately staged candidate/acceptance cycles (see latest roadmap below) | Planning implemented; candidate development pending |
| v1.3.08 | Final instructional, visual, hosted and regression acceptance; review all open deficiencies and obtain explicit author approval | Planned |
| v1.4.00 | Chapter 4 milestone, cumulative patch and full-source ZIP; official release only under existing approved deployment workflow | Not authorized |

Subdivide into small independently verifiable hotfixes as needed; sequence
numbers are provisional except v1.3.01. Do not consolidate or deploy without
author authorization. Integrate routine validation in each implementation.

### Interactive and animation candidates (not author-approved)

- Highest value: Rutherford scattering with impact parameter, incident energy
  and nuclear charge controlling physically modeled trajectories and angular
  scattering. Compare head-on limit, far impact parameter limit and formula;
  test energy/angular momentum consistency, finite-angle fractions and model
  range. Pair with the appropriate existing figure in a native tab-set if
  aligned. No invented measured data.
- Bohr level/transition and isotope shifts: reuse the accepted Chapter 3
  hydrogen interactive via an existing link or reference where suitable;
  only create a separate model if reduced mass or correspondence is a distinct
  learning objective. Do not modify the protected Chapter 3 HTML. Verify
  ionization, energy differences, Z scaling, reduced mass and convergence.
- Franck–Hertz: potential conceptual apparatus/current interactive or Manim
  scene tracing excitation/collection, clearly labeled illustrative rather
  than measured; threshold spacing, retarding voltage and model limits.
- Consider characteristic X-ray/Moseley plot only for a genuinely distinct
  instructional objective; distinguish approximate lines from measured spectra.
- New Manim scenes only when motion improves understanding beyond static
  figures/JS. Preserve realistic backgrounds with quantitative overlays;
  standalone single-cell scenes, source/assets, environment and render
  instructions under Manim, separate from book build, accepted video and
  poster only after technical and author visual verification.

## v1.3.03 implementation

All seven worked examples now follow the prior-chapter named example and
collapsed narrative solution pattern. See [the worked example record](CHAPTER04_WORKED_EXAMPLE_NARRATIVE_v1.3.03.md).
All mathematical material and computational checks are retained verbatim;
v1.3.03.01 adds a shared display-only wrap toggle without editing notebooks;
v1.3.03.02 adds argument-aware short continuations and a solid blue active
icon matching the latest IntroPhysics implementation. v1.3.03.03 corrects
the independent-block browser assertion after the hosted failure; production
wrap code is unchanged.
A further pedagogical refinement may be authorized separately; numerical
verification should remain a concise variable-based calculator.
Scientific findings remain pending specific approval.

## v1.3.04 implementation

Author approved original problems 1, 3 and 6 for three in-class meetings;
original problems 2, 4, 5, 7, 8 and 9 are homework. Cells 24–25 now contain
independently numbered sections with Chapter 3 formatting and Chapter 4
submission filenames. All nine questions are retained verbatim apart from
formatting. No scientific or solvability edits. Next: v1.3.05 read-only figure,
historical source and media audit; obtain specific approval before changes.

## Permanent gates and final acceptance checklist

For every release preserve previous chapters, historical sources, all 51
Chapter 3 fingerprints, notebook execution and source/visual/physics gates.
Use the existing workflow without weakening it. Full rendered checks across
all active pages: Colab links and downloads, zero Binder/Thebe initializations,
allowlisted cleanup report, no duplicate declarations or uncaught JS errors.
Maintain Chapter 3 physics, figure/model, active Manim, direct/manual
responsive tests (120 cases) and rendered tab tests. Add chapter-specific tests
rather than replacing existing checks. Apply visual-first 78/2/20 geometry,
three-pixel alignment, no clipping, intrinsic aspect ratio and responsive
iframe sizing; test every control, reset, light/dark, keyboard and direct links
on desktop, tablet and phone across the established zoom range. Use hosted
diagnostics (HTML, geometry, screenshots, traces) on failures, distinguishing
viewport-contraction testing from real zoom. Add Chapter 4 protection hashes
after author-approved visuals, without removing Chapter 3 hashes.

- [ ] Seven worked examples scientifically and narratively accepted.
- [x] All nine original problems retained once and meeting allocation accepted.
- [ ] All eleven figure entries and historical/media sources reviewed.
- [ ] Approved interactives and Manim scenes scientifically tested and visually accepted.
- [ ] All Chapter 3 preservation, physics and 120 responsive cases pass, plus new tests.
- [ ] Hosted clean build, rendered integrity, Colab/download and browser gates pass.
- [ ] Author explicitly accepts Chapter 4 and authorizes v1.4.00 consolidation.

Local verification and hosted evidence are tracked in
[BASELINE_VALIDATION.md](BASELINE_VALIDATION.md); report limitations explicitly.

### v1.3.05 audit outcome

See [figure and media audit](CHAPTER04_FIGURE_MEDIA_AUDIT_v1.3.05.md) for F01–F11 proposals, historical sources and remote verification limitations. Next: obtain figure-specific approval for F03/F04 and Rutherford interactive scope before v1.3.06; no asset changes yet.

## Author-approved v1.3.06 roadmap

F03/F04 development and replacement of remote figures with original local artwork where possible approved. See [model foundation](CHAPTER04_RUTHERFORD_MODEL_v1.3.06.01.md).

| Version | Scope |
|---|---|
| 1.3.06.01 | Model foundation (implemented) |
| 1.3.06.02 | Rutherford static figures (candidates generated; revised candidates accepted) |
| 1.3.06.02.01 | Typography refinement (author accepted) |
| 1.3.06.02.02 | Compact right sidebar and content-width optimization (implemented; hosted pending) |
| 1.3.06.03 | Rutherford JS interactive |
| 1.3.06.04 | Integration and responsive verification |
| 1.3.06.04.01 | Book-wide reading-time banner (implemented; hosted pending) |
| 1.3.06.04.02 | Rutherford interactive viewport optimization (candidate prepared; awaiting author acceptance) |
| 1.3.06.04.02.01 | Typography refinement (candidate prepared; awaiting author acceptance) |
| 1.3.06.04.02.02 | Lineweight and marker scale refinement (candidate prepared; awaiting author acceptance) |
| 1.3.06.04.03 | Viewport, typography and lineweight acceptance and integration (implemented; hosted verification pending) |
| 1.3.06.05 | Differential scattering geometry (all four criteria approved; trajectory revision requested) |
| 1.3.06.05.01 | F05 beam trajectory refinement (candidate generated; pending trajectory acceptance) |
| 1.3.06.05.02 | F05 acceptance and integration (implemented; hosted verification pending) |
| 1.3.06.06 | Bohr orbital and energy diagrams (candidates generated; pending author acceptance) |
| 1.3.06.06.01 | F06 acceptance and integration (implemented; hosted verification pending) |
| 1.3.06.07 | Hydrogen spectra (candidates generated; author accepted) |
| 1.3.06.07.01 | F07 logarithmic energy-level refinement (author accepted) |
| 1.3.06.07.02 | F07 acceptance and integration (implemented; hosted verification pending) |
| 1.3.06.08 | Characteristic X-ray transitions |
| 1.3.06.09 | Moseley experimental graph reconstruction |
| 1.3.06.10 | Franck–Hertz apparatus and graph |

Historical data and licenses must be verified; schematic substitutes require approval. Existing science-change and visual acceptance gates remain in force.

## v1.3.06.02 status

See [static figure candidates](CHAPTER04_RUTHERFORD_FIGURES_v1.3.06.02.md). F03/F04 generated, not integrated. Obtain explicit visual acceptance before replacement; next interactive development retains 78/2/20 layout.


## v1.3.06.02.01 typography refinement

Revised F03/F04 candidates received author acceptance. Next v1.3.06.02.02: compact right sidebar and content-width optimization, then v1.3.06.03 interactive. Preserve accepted asset hashes and test book-wide responsive layout before acceptance.

## v1.3.06.02.02

All five v1.3.06.02.01 static candidate criteria explicitly accepted; no revisions requested. Six fingerprints added (four assets, generator, model). Compact desktop contents CSS implemented; hosted acceptance pending. Next v1.3.06.03 standalone interactive; no candidate integration until v1.3.06.04.

## v1.3.06.03

Standalone candidate at `Design/candidates/rutherford/rutherford-interactive.html`; author visual acceptance and browser verification pending. Next v1.3.06.04 integration only after approval.

## v1.3.06.04 integration

Author explicitly approved all six interactive criteria: graph proportions/right-side controls; trajectory geometry/context; typography/arrows/labels; impact parameter and energy controls; readouts/reset; responsive behavior and light/dark appearance. No revisions. F03 standalone and F04 static-first native tab-set integrated; accepted SVG and HTML copied byte-for-byte. Existing 57 hashes retained; five additional file hashes and two presentation-block hashes. Source checks and 90 JS/Python cases passed; 12 standalone Chromium cases passed via set_content (viewport contraction, not actual browser zoom). Full JupyterBook build, rendered tabs, iframe resizing and hosted regression matrix pending; loopback HTTP blocked locally, JupyterBook unavailable. Intermediate word-wrap archives absent from reconstructed baseline. Next v1.3.06.05 differential scattering geometry after hosted review.

## Planned book-wide reading-time banner (author requested)

Schedule v1.3.06.04.01 as a documentation/source audit and port of the IntroPhysics reading-time banner before F05 development, subject to hosted Rutherford review. Obtain the current IntroPhysics source and inspect its estimator, metadata, markup, CSS, icons and regression tests before implementation. Reuse the existing methodology and visual design; do not invent estimates or change the algorithm without author approval. Display Before class (required conceptual reading), Worked examples (separate study time and example count), and chapter-specific Last revised date below each instructional chapter title. Exclude homework and in-class problem completion from conceptual reading estimates; verify against the source methodology and flag discrepancies. Preserve accurate revision dates for unchanged chapters; do not substitute build dates. Audit all instructional chapters, including accepted Chapters 1–3, allowing only the explicitly requested banner addition, with no changes to protected figure blocks, assets, scientific content or existing gates. Verify desktop/mobile, light/dark, keyboard/accessibility, counts, estimation reproducibility and rendered placement. Split implementation and hosted acceptance into further subreleases if needed. Retain all 64 fingerprints and existing responsive tests. No deployment or consolidation without authorization. F05 and later roadmap identifiers remain unchanged.

## v1.3.06.04.01 implementation and next task

The IntroPhysics banner, estimator, source/parsed audit and publication contracts are ported. See READING_METADATA_GUIDE.md for the 12-chapter inventory, 68 visible worked examples and verified dates. All notebooks and 64 fingerprints remain unchanged. Local parse-only build and exact banner validation passed; strict executed build and browser gates remain required and pending hosted evidence.

Next v1.3.06.04.02 — Rutherford interactive viewport optimization. Address the author's report that the lower negative-y region cannot be reached via the controls and consumes too much space. Inspect the full control-domain trajectory envelope, then reduce unused lower viewport space and enlarge the visible graph without distorting axes, changing scattering physics or clipping paths/labels. Keep the 78/2/20 layout, graph-centered controls, reset, readouts, themes and mobile stacking. Preserve F03/F04 static art and all Chapter 3 fingerprints. Modify accepted interactive presentation only within the explicitly requested viewport scope; record old and proposed new hashes, retain original acceptance, and require author acceptance before refreshing protected presentation baselines. Do not develop F05 until this refinement and appropriate verification are complete.

## v1.3.06.04.02 candidate and next task

The revised standalone candidate is Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.html. See CHAPTER04_RUTHERFORD_VIEWPORT_v1.3.06.04.02.md and the candidate fingerprint registry for geometry, tests, acceptance criteria and reproduction instructions. The established F03/F04 art, active interactive and all 64 accepted fingerprints remain unchanged. The original reading-time banner is retained.

Next v1.3.06.04.03 (only with explicit author acceptance): promote the viewport candidate byte-for-byte to the existing active interactive path, retain the original accepted version and proof, establish the new accepted hash for the revised interactive only, and extend integrated rendered verification to the new viewport. Preserve F03/F04, notebook presentation blocks, all Chapter 3 protection and existing tests. Do not advance to F05 until this revision is accepted and appropriate integration evidence is recorded.

## v1.3.06.04.02.01 typography refinement

The author indicated the viewport is better but text needs to be larger, then requested the proposed typography refinement. The latest candidate is Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.01.html; see CHAPTER04_RUTHERFORD_TYPOGRAPHY_v1.3.06.04.02.01.md and its separate candidate registry. Preserve the older candidate, original active interactive, reading-time metadata and all accepted fingerprints; no notebook changes. The next v1.3.06.04.03 promotion requires author acceptance of the latest viewport and typography candidate.

## v1.3.06.04.02.02 line and marker refinement

The author confirmed that the text was fixed and requested adjusted linewidth and marker scale. The latest standalone candidate is Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.02.html. See CHAPTER04_RUTHERFORD_LINEWEIGHT_v1.3.06.04.02.02.md and the separate candidate registry. Typography, viewport, controls, model, reading banner, notebooks and all accepted hashes are unchanged; earlier candidate files are retained. Await explicit author acceptance of the latest overall candidate before v1.3.06.04.03 promotion.

## v1.3.06.04.03 final Rutherford integration

The author approved all four v1.3.06.04.02.02 final visual criteria, no revisions; preceding viewport and typography feedback resolved. Integration authorized and the final versioned candidate was copied byte-for-byte to the existing active HTML. See CHAPTER04_RUTHERFORD_FINAL_ACCEPTANCE_v1.3.06.04.03.md and the updated Rutherford baseline. Refresh only the active asset fingerprint, retain its old accepted version as a protected historical file, and add the new versioned candidate hash (65 checks total, 63 prior checks unchanged). Notebook, scientific content, accepted F03/F04, frame resizing, reading banner, chapter dates and all other accepted assets are unchanged. All original and additive gates retained; hosted verification remains required. Next v1.3.06.05 differential scattering geometry after appropriate integration/hosted review; obtain author acceptance before promoting new visual assets.

## v1.3.06.05 differential scattering geometry

Original F05 candidate prepared using the existing model and an exact projected detector band. See CHAPTER04_F05_CANDIDATE_v1.3.06.05.md and CHAPTER04_F05_CANDIDATE.json. Candidate-only work proceeds on the author's request to implement the next subrelease; hosted Rutherford evidence is still pending and is not waived. Preserve the existing notebook, textbook figure and all 65 acceptance checks. Obtain F05 author acceptance and appropriate hosted verification before v1.3.06.05.01 integration; v1.3.06.06 Bohr diagrams remain planned thereafter.

## v1.3.06.05.01 F05 beam trajectory refinement

Author approved all four original criteria and requested one example trajectory from the beam. See CHAPTER04_F05_TRAJECTORY_v1.3.06.05.01.md and separate candidate registry. All original F05 artifacts are retained; revised candidate generated from exact Rutherford reference trajectory with an explicit finite detector radius. Existing F05 remains published. Obtain acceptance of the new trajectory before v1.3.06.05.02 integration; hosted evidence remains pending.

## v1.3.06.05.02 F05 acceptance and integration

Author explicitly accepted the revised beam trajectory and authorized integration, completing all five criteria. See CHAPTER04_F05_FINAL_ACCEPTANCE_v1.3.06.05.02.md and CHAPTER04_F05_ACCEPTED_BASELINE.json. Exact accepted SVG integrated with native figure label, responsive width and approved attribution/caption; only F05 figure block changed. 65 previous protection checks plus 15 F05 checks. Hosted execution/browser verification remains required, no deployment or consolidation. Next v1.3.06.06 Bohr orbital and energy diagrams (candidates only).

## v1.3.06.06 Bohr orbital and energy diagrams

Original complementary F06 candidates prepared using chapter-defined Bohr radius and energy. See CHAPTER04_F06_CANDIDATE_v1.3.06.06.md and CHAPTER04_F06_CANDIDATE.json. Preserve existing hydrogen-energy-fig and hydrogen-spectrum-fig, all notebooks and 80 checks. Await author acceptance before v1.3.06.06.01 integration, then v1.3.06.07 hydrogen spectra. Hosted execution and browser evidence remain pending.

## v1.3.06.06.01 F06 acceptance and integration

Author explicitly approved all four criteria, no revisions, and authorized integration. Exact SVG pairs promoted to native Fig. 4.6 with Orbital radii first, Energy levels second, intrinsic fit and a single caption/credit. See CHAPTER04_F06_FINAL_ACCEPTANCE_v1.3.06.06.01.md and CHAPTER04_F06_ACCEPTED_BASELINE.json. Only F06 figure block changed; retain 80 prior plus 13 F06 protection checks. Hosted full execution and responsive browser verification pending. Next v1.3.06.07 hydrogen spectra, candidate-only.

## v1.3.06.07 hydrogen spectra

Original F07 complementary candidates prepared: calculated vacuum Balmer emission/absorption spectrum and schematic Lyman/Balmer/Paschen emission transitions. See CHAPTER04_F07_CANDIDATE_v1.3.06.07.md and CHAPTER04_F07_CANDIDATE.json. Existing historical observation/schematic and caption remain unchanged. Proposed native tabs preserve the original illustration and experimental context separately; author approval required before integration. Preserve all 93 prior checks, no active scientific/visual changes. Next v1.3.06.07.01 integration if approved, then v1.3.06.08 characteristic X-ray transitions. Hosted evidence remains pending.

## v1.3.06.07.01 logarithmic energy-level refinement

Author approved three F07 criteria, pending transition geometry/spacing; requested more accurate levels using a logarithmic axis. New transition-only candidate uses exact reduced-mass binding energies on inverted logarithmic scale. Spectrum and both original candidates unchanged. See CHAPTER04_F07_LOG_CANDIDATE_v1.3.06.07.01.md and its registry. Await final approval before v1.3.06.07.02 integration; preserve experimental illustration and approved three-tab plan, all 93 checks and hosted gates.

## v1.3.06.07.02 F07 acceptance and integration

All four author approvals recorded. Exact accepted SVGs and original experimental GIF in native Fig. 4.7 tabs; original caption context and credit retained. See Design/CHAPTER04_F07_FINAL_ACCEPTANCE_v1.3.06.07.02.md and CHAPTER04_F07_ACCEPTED_BASELINE.json. Historical candidate tests retained using preintegration source fixture; active source/rendered/browser gates added. Hosted verification pending. Next v1.3.06.08 characteristic X-ray transitions.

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

## v1.3.06.08 — Characteristic X-ray Transitions

Two original Matplotlib diagrams for xray-transition-fig: vacancy creation and radiative filling; K and L series shell transitions. Shell radii and energies are schematic, not measured or calibrated. L-beta denotes N-to-L in the simplified shell model, not a complete spectroscopic multiplet classification. Only selected electrons shown; incident scattering and nonradiative pathways are not depicted. Proposed native tabs: Vacancy and emission; Shell transitions. Retain original OpenStax attribution in the shared caption when approved. No active notebook or published assets changed.

Author acceptance pending. Local tests: 3 new tests (shell order, endpoints/positive energy, deterministic SVG/PNG and canvas), 74 Chapter 4 protections, 17 active pages, 8 release notes, 4 original Bohr, 2 layout, 2 panel passed. Current stale checkout retains 22 Chapter 3 mismatches; previous hosted screenshot confirms 51/51 on GitHub at failed F06 missing-file run. No new hosted run or rendered build. All 125 requirements unchanged. Candidate assets and source hashes recorded separately.

Next: v1.3.06.08.01 acceptance and integration if approved; then Moseley.

### v1.3.06.08.01 — Figure Reproducibility Environment Hotfix
Hosted run 141701975549 passed all 125 protections but failed historical Bohr regeneration under Matplotlib 3.11.2. Mandatory portable checks now cover F06 layout, panels and F08; exact historical replay is separate. F08 remains pending author acceptance. Hosted rerun required before acceptance.

### v1.3.06.08.02 — F08 Annotation Containment Refinement
Hosted baseline run 141742703240 accepted. Three criteria approved; revised right-panel text wrapping and title placement, with renderer bounds assertions. Both 11.5 × 6 inch canvases retained. Three local X-ray tests passed. No integration; next v1.3.06.08.03 after explicit approval. Full hosted regression pending.


## v1.3.06.08.03 — F08 Acceptance and Integration

All five author criteria approved for v1.3.06.08.02. Exact SVGs promoted without regeneration; native static-first tabs preserve xray-transition-fig and OpenStax reference. Existing 125 requirements retained; 11 additional F08 checks (10 file hashes and one presentation block). Hosted baseline v1.3.06.08.01 run 141742703240 accepted per prior review. New hosted build and responsive matrix pending. Next: v1.3.06.09 Moseley experimental graph.

## Security-aware reproducibility — v1.3.06.08.04
Security updates supersede historical pins. Record old versions for provenance only; never require installation of known vulnerable dependencies. Preserve accepted SHA-256 fingerprints and run portable scientific and deterministic tests in maintained environments. Audit resolved build, figure and Manim dependencies before milestone publication; review legacy Conda manifests separately and resolve findings before author milestone approval. No accepted artwork regenerated. Patched runtime and online advisory audit pending (local network unavailable).


## v1.3.06.09 — Moseley experimental graph

Hosted v1.3.06.08.04 run 142163217484 accepted for source, build, rendered and responsive checks; security alert remains open. See SECURITY_EXPOSURE_v1.3.06.09.md for read-only exposure audit and required milestone printf correction. Candidate F09 uses 92 original measurements from Moseley (1914) Tables I–II; approximate alpha relations are separate dashed guides. See CHAPTER04_F09_CANDIDATE_v1.3.06.09.md and candidate registry. No published figure or notebook changes; author review required. Next: v1.3.06.09.01 F09 acceptance and integration, only after explicit approval. Before v1.4.00, correct milestone printf and review security findings without weakening gates.


## v1.3.06.09.01 — F09 Two-Column Legend Refinement

All four v1.3.06.09 criteria approved; author requests two-column measured-lines legend. The requested revision prevents immediate integration. Revised candidate preserves the exact plot and all prior artwork; see CHAPTER04_F09_LEGEND_REFINEMENT_v1.3.06.09.01.md. v1.3.06.09.01 is assigned to this candidate refinement; v1.3.06.09.02 is reserved for acceptance and integration after explicit legend approval. No hosted or deployment action.


## v1.3.06.09.02 — F09 Acceptance and Integration

All four original author criteria and the revised two-column legend explicitly approved. Exact v1.3.06.09.01 SVG copied to Chapter_4/F09-moseley-experimental.svg without regeneration. Single native figure retains moseley-experiment-fig, proposed caption and both historical and OpenStax references. Existing custom-wide-figure CSS used (up to 900px, intrinsic aspect ratio); no production CSS change. 136 previous protections plus 11 F09 file hashes and one presentation block = 148. Local: 148/148 protections, 17/17 active pages, four F09 data/physics/hash/legend tests, six geometry tests, eight release-note tests, YAML parse, synthetic rendered-parser fixture and 12 Chromium set_content geometry fixtures passed. Full F09 reproduction test blocked by installed Pillow 12.3.0 below required 13.0.0; no vulnerable dependency installation or accepted artwork regeneration. JupyterBook/Docutils absent; HTTP browser invocation blocked by administrator policy; full rendered build and hosted responsive suite pending. All existing gates retained, three additive F09 invocations. Security alert and milestone printf issue remain open, no gate changes. No deployment, consolidation or handoff. Next: v1.3.06.10 Franck–Hertz candidates after hosted acceptance.


## v1.3.06.10 — Franck–Hertz Apparatus and Experimental Graph

Original F10 modern teaching schematic and F11 approximate digitization of 29 visible original markers, using the author-supplied 1914 paper (p. 462, Fig. 3). Local primary source in _static/references, linked from existing F11 caption at author request. Proposed single figures retain IDs and attribution; no artwork integration. See CHAPTER04_F10_F11_CANDIDATE_v1.3.06.10.md and registry. Existing 148 protections retained. Next: v1.3.06.10.01 acceptance and integration only after explicit approvals (or candidate refinement if requested). Outstanding security alert and milestone printf issue still tracked.


## v1.3.06.10.01 — F10 and F11 Acceptance and Integration

All four criteria explicitly approved with no requested revisions. Exact candidate SVGs promoted to native single figures 4.10 and 4.11; original IDs, historical attribution, local paper and scientific exposition preserved. Add 18 file/presentation checks to the previous 148 (166 total); source, rendered and responsive integration gates added. Archived candidate-era test preserves original hash; active test now verifies exact integration. Hosted acceptance pending. Chapter 4 artwork integration complete; outstanding security alert, milestone printf and final chapter verification remain before v1.4.00. No deployment or consolidation.


## v1.3.07 — Chapter 4 Media Development Planning (author approved)

All seven media developments from the deployed-page audit explicitly approved, with no additional directions. See [detailed media plan](CHAPTER04_MEDIA_DEVELOPMENT_PLAN_v1.3.07.md) for scientific scope, placement, acceptance checks and integration preservation requirements. This supersedes the conditional media-planning entry only; prior history and scientific-scope restrictions remain. The baseline is v1.3.06.10.01 with 166 protections; author acceptance of media scope is not acceptance of future candidates.

| Candidate | Acceptance/integration (only after explicit approval) | Development |
|---|---|---|
| v1.3.07.01 | v1.3.07.01.01 | Existing Thomson video presentation |
| v1.3.07.02–v1.3.07.02.01 | v1.3.07.02.02 (closed, not integrated) | Franck–Hertz interactive (F11) — skipped by author |
| v1.3.07.03 | v1.3.07.03.01 | Rutherford detector interactive (F05) |
| v1.3.07.04 | v1.3.07.04.01 | Moseley data interactive (F09) |
| v1.3.07.05 | v1.3.07.05.01 | Classical atomic collapse Manim animation |
| v1.3.07.06 | v1.3.07.06.01 | Franck–Hertz laboratory video |
| v1.3.07.07 | v1.3.07.07.01 | Optional Gustav Hertz historical video |

Next v1.3.07.01 candidate only. Handle author revisions in independently identified subreleases, preserving historical fingerprints. v1.3.08 remains final chapter/security/hosted verification including milestone printf correction; v1.4.00 requires separate authorization. Nothing deployed or integrated by planning.

## v1.3.07.01 — Existing Video Presentation Standardization

Candidate only: original Veritasium Thomson video JUJPyQtoB5E (2:16), native Watch tip, titled 16:9 player, credit, focused prompt and direct link; see [candidate audit and author checklist](CHAPTER04_THOMSON_VIDEO_CANDIDATE_v1.3.07.01.md). Watch page identity verified but playback stalled and direct embed reported Error 153; actual hosted embed, audio, captions and author acceptance pending. Standalone preview and additive source/geometry gates supplied. All 166 prior protections retained. No notebook, scientific content, artwork, metadata, production CSS or dependencies changed. Next v1.3.07.01.01 only after explicit approval and live media verification; no deployment or consolidation.

## v1.3.07.01.01 — Thomson Video Acceptance and Integration

All five author criteria explicitly approved, including successful embedded playback and captions, with no revisions. Exact Watch block integrated in cell 0 only. See [acceptance record](CHAPTER04_THOMSON_VIDEO_ACCEPTANCE_v1.3.07.01.01.md). Prior candidate registry and archived original cell/test preserved. 166 prior protections plus ten file hashes and one presentation hash = 177. New source, native rendered and responsive gates; full hosted verification pending. Required reading counts unchanged. Next v1.3.07.02 Franck–Hertz interactive candidate; no deployment, consolidation or handoff.

## v1.3.07.02 — Franck–Hertz Experiment Interactive

Standalone original interactive candidate, exact source generation, 4.9 eV quantized loss and independent retarding criterion, model collection fraction separated from all 29 historical digitized markers. 78/2/20 responsive design, play/pause, sweep and reset. Proposed static-first F11 tabs preserve original artwork, identifier, caption, historical PDF and attribution. See [candidate record and author checklist](CHAPTER04_FH_INTERACTIVE_CANDIDATE_v1.3.07.02.md). 177 existing protections retained. No student-facing notebook or active assets changed. Next v1.3.07.02.01 only after explicit acceptance; hosted browser verification pending.

## v1.3.07.02.01 — Franck–Hertz Interactive Simplification

Author requests fewer parts and combined graphs. Revised [candidate](CHAPTER04_FH_INTERACTIVE_COMBINED_v1.3.07.02.01.md) combines historical current (left/blue) and modeled fraction (right/teal) on one voltage axis with compact readouts, two sliders, Play/Pause and Reset. Remove redundant sweep. Exact model/data and original candidate protected; no production changes. v1.3.07.02.01 is a candidate revision, not the previously reserved integration. Next v1.3.07.02.02 only after explicit revised candidate acceptance. 177 prior checks retained.

## v1.3.07.02.02 — Franck–Hertz Interactive Closure

Author explicitly directs skipping the candidate because the modeled collector response does not adequately convey the historical data. Record [disposition](CHAPTER04_FH_INTERACTIVE_DISPOSITION_v1.3.07.02.02.md); no acceptance/integration. Both candidate versions remain historical, all F10/F11 exact assets and presentation, paper, notebooks and gates unchanged. Next planned v1.3.07.03 Rutherford scattering detector candidate. No further work on this interactive, deployment, consolidation or handoff.

## v1.3.07.03 — Rutherford Scattering Detector Interactive

[Standalone candidate and author checklist](CHAPTER04_RUTHERFORD_DETECTOR_CANDIDATE_v1.3.07.03.md). Full 10° spherical annular detector, one log expected-count curve, angle/energy/material/thickness controls, mean count density and cumulative fraction. Distinct from F04 individual trajectory. No fitting or empirical count claims; finite annular cross section validated against independent quadrature. F05 static-first native tabs proposed, accepted caption/image/identifier retained. All 177 previous protections retained. Candidate only; next v1.3.07.03.01 on explicit acceptance, otherwise refinement. No deployment or consolidation.

## v1.3.07.03.01 — Rutherford Detector Target Toggle

Author requests symbol-only Au/Pt/Ag toggle above Detector angle. [Revised candidate](CHAPTER04_RUTHERFORD_DETECTOR_TOGGLE_v1.3.07.03.01.md) uses native accessible radios and visible selection/focus. The original model, graph and remaining controls unchanged; original candidate preserved. Previously reserved .03.01 integration is used for candidate refinement; v1.3.07.03.02 reserved for explicit revised candidate approval and integration. 177 prior protections retained; no production changes.

### v1.3.07.03.02 — Rutherford detector acceptance and integration

Author explicitly approved revised v1.3.07.03.01, including symbol-only target toggle and placement. [Acceptance and integration record](CHAPTER04_RUTHERFORD_DETECTOR_ACCEPTANCE_v1.3.07.03.02.md). Exact accepted HTML and proposal promoted to F05 static-first native tabs; all 177 prior protections retained, additional active protection and rendered/browser verification gates. Hosted verification pending. Next v1.3.07.04 Moseley experimental data interactive only on request. No deployment, consolidation or handoff.

### v1.3.07.04 — Moseley experimental data interactive candidate

[Candidate preview, scientific design and acceptance checklist](CHAPTER04_MOSELEY_INTERACTIVE_CANDIDATE_v1.3.07.04.md). All 92 historical observations, frequency/√frequency axis toggle, spectral-line and measured-point selection, optional alpha-law guides with no missing-element predictions. Exact notebook, accepted F09 and cumulative protections retained. Author explicitly requested removal of standalone Franck–Hertz source-test workflow invocation after a missing-file error; exact protected source included as recovery copy. Integration reserved for v1.3.07.04.01 after explicit author approval; hosted verification pending. No deployment, consolidation or handoff.

### v1.3.07.04.01 — Moseley math typography refinement

Author requested fully typeset radical and hertz exponent. Revised offline candidate uses MathText vector outlines of LaTeX math expressions for the frequency labels, scale buttons and root readout. Exact model, original candidate and F09 tab proposal retained; no integration. Revised acceptance/integration reserved for v1.3.07.04.02 after explicit approval.

### v1.3.07.04.02 — Moseley interactive acceptance and integration

Author approved all five criteria and revised math typography. [Acceptance and integration record](CHAPTER04_MOSELEY_INTERACTIVE_ACCEPTANCE_v1.3.07.04.02.md). Exact candidate HTML and tab proposal promoted to Figure 4.9, preserving all 200 inherited protections and scientific content. New integrity and rendered/browser checks; hosted verification pending, including prior missing Franck–Hertz dependency recovery. Next v1.3.07.05 classical atomic collapse Manim animation only on request. No deployment, consolidation or handoff.

### v1.3.07.04.03 — Rendered interactive link validation hotfix

Correct F05/F09 fallback validation for equivalent local URLs and byte-identical Sphinx download copies. Preserve accepted content and historical checker hashes; add targeted CI tests. Hosted verification pending. Next planned v1.3.07.05 unchanged.

### v1.3.07.04.04 — Moseley Browser Regression and Axis Label Containment

Hosted run 142322093596 passed rendered fallback checks but failed standalone label containment. Both candidates corrected with central SVG baseline; original bytes archived. Hosted verification pending before v1.3.07.05.

### v1.3.07.04.05 — Moseley Mobile Point Selection and Browser Regression Completion

Hosted run 142330127862 reached mobile point selection after passing integrated tabs. Correct overlapping hit regions in both candidates and active HTML; archive prior bytes. Hosted acceptance pending before v1.3.07.05.

### v1.3.07.04.06 — Rejected Candidate Cleanup and Deployment Scope Reconciliation

Rejected Franck–Hertz interactive candidates removed from active source and mandatory runtime tests; accepted static figures and all other gates retained. Hosted run 142336885150 verified the three prior corrections but stopped at the rejected candidate; full deployment remains pending. See the rejection manifest and corrective report. Classical collapse animation v1.3.07.05 remains pending hosted acceptance; infrastructure optimization is proposed, not implemented.

## v1.3.07.04.07 — Thomson Video Alignment and Browser Failure Aggregation

Hosted run 142345049651 confirmed rejected candidate exclusion and reached the accepted Thomson integrated centering gate. Apply a Thomson-only CSS margin/float override; retain original geometry tolerances and add computed ancestor diagnostics. Aggregate all 20 existing browser invocations with per-suite logs, timing and nonzero final status on any failure. Actual rendered book verification pending.

## v1.3.07.04.08

Hosted run 142351543228: all 20 mandatory browser suites passed, including Thomson integrated alignment and rejected candidate exclusion; Pages deployment successful. Baseline 450.6 s; browser 249.23 s; exact per-suite timings recorded in CHAPTER04_HOSTED_BASELINE_v1.3.07.04.07.json.

### Infrastructure roadmap (reconciled)
- .08 shared preflight, dependency caching and scientific profiling (verified through .08.01).
- .08.01 shared preflight contract compatibility; hosted run 142357909886 stopped at obsolete reading assertions.
- .09 two-worker browser aggregation (hosted accepted).
- .10 isolated scientific parallelization; defer Chapter 3 sharding and concurrent/incremental builds.
- .10.01 browser timeout resilience; hosted acceptance required before .11.
- .11 focused development validation.
- .12 exact-source promotion and artifact reuse.
- .13 comprehensive infrastructure acceptance and performance comparison.
- v1.3.07.05 resume classical atomic collapse animation after acceptance.

Hosted run 142373943299: 60/60 preflight and 20/20 browser commands passed, Pages deployed, both caches saved. Elapsed job span 592.58 s; full records in CHAPTER04_HOSTED_BASELINE_v1.3.07.04.08.01.json. Warm cache and parallel performance remain unverified.

## v1.3.07.04.10 — Scientific Parallelization and Validation Critical-Path Optimization

Hosted pilot PR #2, run 52650467008, artifact 18199553222: 80/80 mandatory invocations and 120/120 Chapter 3 responsive cases passed; deploy and milestone skipped. Main af684122 unchanged. Browser wall 189.75 s, cumulative 377.83 s; scientific 84.95 s. Active ruleset 30851657 independently verified via REST: default branch, no bypass, PR and strict build required, deletion and non-fast-forward restrictions.

Only the four contiguous Rutherford viewport commands (scientific indices 20–23) overlap. Their source reads immutable HTML and JSON, hashes and evaluates 7,171 cases per invocation in process-local VM contexts, with no shared writes. Remaining 31 commands stay sequential; source/rendered and browser manifests unchanged. Two workers default for scientific; --workers 1 fallback; per-command temporary directories and logs, POSIX process-group timeout, ordered summaries and strict failure at batch boundary. Chapter 3 sharding and incremental builds deferred. Hosted acceptance pending.

## v1.3.07.04.10.01 — Browser Timeout Resilience

Hosted run 52652098330 (artifact 18200367934) partially accepted: 79/80 mandatory invocations, 49/120 Chapter 3 responsive cases, 28,684/28,684 Rutherford numerical cases and 8/8 scientific scheduler tests. Chapter 3 browser suite exited 124 at its 180-second limit; other 19 browser suites passed. Scientific wall 72.88 s, Rutherford group wall 37.42 s, cumulative 70.11 s. Production unchanged; deploy and milestone skipped.

Set an exact-command timeout override of 600 seconds for the comprehensive Chapter 3 browser suite; retain 180 seconds for all others. Record timeout_seconds per suite and timeout budgets in metrics; preserve strict timeout failure, process-group cleanup, two-worker scheduling and all manifests. Add synthetic regression tests for selection, override execution and failure accounting. Hosted acceptance pending.

## v1.3.07.04.11 — Focused Development Validation

Hosted acceptance: workflow 52653618126, artifact 18200593987, commit 144d26088cda4f8b298f8dd1d47da11da695aa79. ZIP CRC and SHA-256 verified (30638fbbbb53b7f7346489ba8f18b7e039b470baf92c2bc8e37fb54f617104b8). 80/80 mandatory invocations, 120/120 Chapter 3 cases, 28,684 Rutherford cases, 17 scheduler tests. Scientific wall 60.62 s, group wall 28.65 s/cumulative 54.75 s; browser wall 199.27 s/cumulative 397.10 s. Chapter 3 budget 600 s, other 19 budgets 180 s. Deployment and milestone skipped.

Separate manually dispatched focused-development job, read-only permissions, development branches only, no deployment or release. Explicit manifest indices; full source checks, indivisible audited Rutherford group, full scientific prerequisites for rendered/browser work, full rendered prerequisites for browser work. Fresh full build for rendered/browser selection. Focused diagnostics explicitly non-promoting; comprehensive pages workflow and manifests unchanged. GitHub workflow_dispatch requires workflow on default branch before hosted dispatch; local CLI available immediately. No default-branch change authorized.


### v1.3.07.04.11.01 — Focused Validation Execution and Isolation

Hosted comprehensive acceptance of v1.3.07.04.11: [workflow 52655142596](https://github.com/saturnaxis/ModernPhysics/actions/runs/52655142596), artifact 18201004385 (SHA-256 `003d9e8f06e48ff1c76b614dad49a30eb24a045bb060d07cc7e274674968f2d2`), exact head `19dfdbbce666dc950bfccc39c6040aeec9347ff6`. All 80 mandatory invocations (12 source, 35 scientific, 13 rendered, 20 browser), 120 Chapter 3 responsive cases (96 + 24), 28,684 Rutherford numerical cases (4 × 7,171), and 17 scheduler regressions (8 scientific + 9 browser) passed. Timings: source 0.93 s; scientific wall 50.74 s / cumulative 69.20 s; Rutherford group 20.53 s / 39.05 s; rendered 1.59 s; browser wall 166.28 s / cumulative 331.77 s (workers 165.50 and 166.27 s). Prior .10.01 scientific/browser wall 60.62/199.27 s (16.3%/16.6% lower respectively; not controlled benchmarks). Chapter 3 browser budget 600 s; other 19 browser suites 180 s. Deploy and milestone skipped. Draft PR #2 retained; production main remained `af6841227f96de57984c25511c2f72a4aa67c3b1`. This is comprehensive acceptance, not focused hosted acceptance.

Restricted push validation on `development/focused/**` reads the committed `tools/focused_selection.json` (exact keys scientific/rendered/browser with unique one-based integer manifest indices); manual dispatch remains development-only. PRs to main independently execute focused planner/execution regressions, never the focused job. Read-only contents permissions, no persisted checkout credentials, no production permissions, no promotion check named build. Every run requires full source checks, expands audited Rutherford group, and conservatively requires all scientific/rendered prerequisites for integrated browser work. Exact standalone browser commands use audited scientific dependencies without rendering; unknown commands require full build. Fresh clean/book build for rendered/integrated selection. Unique diagnostics directories outside the checkout, explicit stage/failure status, selection digest and Git commit/tree/clean provenance; hosted validation rejects dirty or mismatched SHA. Plan-only is not a validation pass. Both schedulers and timeout policies, comprehensive workflow/manifests, accepted assets and exact-source protections remain unchanged. Focused success never authorizes promotion. Hosted focused success and deliberate failure must be verified separately before advancing to .12.


### v1.3.07.04.12 — Exact-Source Promotion and Artifact Reuse

Hosted acceptance of v1.3.07.04.11.01 (commit `f126a775499dd4154155cf7543701665b5d42b2f`): comprehensive [run 52658150239](https://github.com/saturnaxis/ModernPhysics/actions/runs/52658150239), artifact 18203231114, SHA-256 `8fc5a8cd3affb75c49511c6b4d6c916fa08dbdcec03d247709d07de3c570197d`, ZIP CRC verified. All 80 mandatory invocations, 120 Chapter 3 cases, 28,684 Rutherford cases, 17 scheduler tests passed; source 0.84 s, scientific 49.82 s (group 21.12 s), rendered 1.46 s, browser 166.27 s (cumulative 332.23 s). 600 s Chapter 3 / 180 s other browser timeouts, two workers; deploy and milestone skipped. Independent PR planner run 52658150246 passed 17 tests. Focused run 52658182885/artifact 18201308498 passed 12 source + 1 scientific invocation; run 52658273508/artifact 18202079150 rejected invalid selection before installation/execution; run 52658582104/artifact 18201879907 passed 12 source + 2 scientific + 1 standalone browser (16 responsive cases), no book build. All three diagnostic ZIP digests and CRCs verified, all non-promoting. Production main `af6841227f96de57984c25511c2f72a4aa67c3b1`, draft PR #2 retained.

Exact-source promotion and same-run artifact reuse: comprehensive build captures clean Git checkout SHA/tree and workflow repository, path, SHA, event, run ID/attempt/ref; on PR this is the tested merge checkout, not necessarily the PR head. Preserve source/scientific/rendered/browser manifests and 80 mandatory commands, scheduler worker/timeout policies, milestone audit and deployment guards. Snapshot complete rendered HTML after rendered verification and require identical bytes after all browser tests. Seal compressed HTML and receipt with per-file size/SHA-256, exact manifest hashes, archive SHA-256 and complete successful scheduler evidence. Upload as a short-lived ordinary artifact, download only by this run/attempt-specific name, verify receipt digest from producer output, source identity, full invocation order/status, browser budgets, inventory and every extracted file into a fresh destination. Reject dirty checkouts, wrong workflows, focused/incomplete evidence, mismatched commit/run/attempt, modified content, duplicates, traversal and links. The required `build` check includes round-trip verification. Only the existing main-only Pages step may use the verified directory; PRs perform the same round-trip but never publish. No cross-run/PR-to-main reuse, cached HTML, or skipped production comprehensive gates. Same-run integrity proof is not independent cryptographic signing or authorization. Prior .11.01 focused workflow remains unchanged. Hosted round-trip and incremental overhead to be verified on draft PR before .13.

Next: .13 comprehensive infrastructure acceptance and performance comparison; then resume v1.3.07.05 classical atomic collapse animation on authorization.

## v1.3.07.04.12.01 — Protected Asset Build Isolation

Hosted partial validation of v1.3.07.04.12, commit `0c440400e68aa9d584a78176817c9ccd5e4929c6`: [run 52659869808](https://github.com/saturnaxis/ModernPhysics/actions/runs/52659869808), diagnostic artifact 18203641853 (ZIP CRC verified, SHA-256 `7909c512a930ed5e75cc6998b3d9dce3ec3b4f95743733703d3072aced10d771`). All 60 source/scientific/rendered invocations passed (12/35/13; wall 0.99/61.21/1.81 s). Book build and Thebe cleanup passed, but exact-source snapshot rejected the dirty checkout before browser validation or artifact sealing. Deployment and milestone skipped. The previous error did not identify the dirty path. The Chapter 3 notebook runs with local CWD and its executed Ulrey figure cell writes `Ulrey1918_Tungsten_Bremsstrahlung.png`, a tracked and protected asset; isolated local reproduction generated different bytes from the accepted baseline.

Use a private temporary IPython profile for both comprehensive and integrated focused book builds. Redirect only Matplotlib saves resolving to that exact protected path into temporary storage outside the checkout; preserve the notebook, scientific calculations, glue figure, accepted PNG, and normal relative media/data access. Keep the canonical checkout clean before and after building; reject any other dirty paths with NUL-delimited Git status diagnostics, never restore or ignore tracked changes. Require actual redirected PNG output and record accepted before/after digests, generated digest, build status and exact source identity in the diagnostic report. Local integrated builds require a clean checkout. Preserve all 80 mandatory invocations, both schedulers, timeout policies, and same-run artifact reuse/promotion guards. Hosted acceptance, including full browser validation and exact-source round-trip, pending.

## v1.3.07.04.13 — Comprehensive Infrastructure Acceptance and Performance Comparison

**Release summary:** Accept the exact v1.3.07.04.12.01 development PR infrastructure and close the optimization/correction series without changing instructional or executable validation files. See [comprehensive acceptance and performance record](CHAPTER04_INFRASTRUCTURE_ACCEPTANCE_v1.3.07.04.13.md).

Hosted run 52662495602, commit f9b7c129b59c28af44c1c56ad5dc588f8f8da4c1, artifacts 18204621902 and 18203888459: 80/80 mandatory commands, 120 Chapter 3 responsive cases, 28,684 Rutherford cases, 17 scheduler regressions, 14 artifact-contract tests, 9 build-isolation tests and 17 independent focused-planner tests passed. Accepted PNG bytes preserved, clean snapshot and same-run artifact round-trip verified independently (325 files, 90,867,056 bytes); deployment and milestone skipped. Both worker/timeout policies and strict production gates unchanged. Scientific wall 74.62 s and browser wall 245.56 s versus prior full PR 49.82/166.27 s; broad slowdown, not a controlled causal benchmark. Retain full coverage and defer additional optimization. Ready to resume v1.3.07.05 candidate development on request; new .13 documentation commit still requires its own comprehensive check. No promotion or new media acceptance.

### v1.3.07.05.01 — Classical Atomic Collapse Animation Acceptance and Integration

Author explicitly approved all five renewed scientific and visual criteria for the corrected v1.3.07.05 animation. Register exact Colab notebook, extracted Manim scene, 25-second MP4 and poster; integrate an accessible, unnumbered Watch player in §4.3, with native controls, no autoplay, text equivalent and direct link. Only the approved classical collapse timescale sentence changes: Bohr-radius initial circular orbit, nonrelativistic classical radiation-loss lifetime of approximately 1.56 × 10⁻¹¹ s. The illustrative cutoff is 0.1 a₀, not a literal physical collision. All other chapter cells, existing protected media, figure numbers and cross-references remain unchanged. Extend existing source, rendered and browser invocations with exact-byte, physics, presentation and responsive playback checks; retain all 80 comprehensive invocations, both two-worker schedulers, timeout policies and exact-source promotion safeguards. See [acceptance record](CHAPTER04_CLASSICAL_COLLAPSE_ACCEPTANCE_v1.3.07.05.01.md). Comprehensive hosted acceptance completed in .06: 80/80 commands, 120 Chapter 3 cases, 28,684 Rutherford cases, all 17 scheduler tests and six actual classical-collapse browser cases passed; exact-source artifact round-trip independently verified (327 files, 92,127,424 bytes). Main unchanged, deploy and milestone skipped. See the hosted acceptance appended to CHAPTER04_CLASSICAL_COLLAPSE_ACCEPTANCE_v1.3.07.05.01.md.

### v1.3.07.06 — Franck–Hertz Laboratory Video Candidate

**Release summary:** Record hosted acceptance of v1.3.07.05.01 (runs 52668316832/52668316822, artifacts 18206802165/18207441488, 80/80 mandatory commands, 120 Chapter 3 responsive cases, 28,684 Rutherford cases, 17 scheduler tests, six new actual collapse playback cases, exact-source receipt and protected assets). Institutional origin and original Franck–Hertz clip ID aFLnOglBxDk verified; title/duration 8:18, English auto-generated captions indicated. Actual playback stalled at 0:00, caption accuracy, full footage/audio and embedded playback unverified; no integration. Prepare separately excluded native Watch candidate following F11, direct fallback, concept prompt, media credit, exact fingerprints and author acceptance checklist. Extend existing lifecycle and contents-layout gates with source/12 fixture cases, retain all 80 commands, historical reconstruction, accepted instructional content, schedulers and artifact safeguards. See [candidate audit](CHAPTER04_FRANCK_HERTZ_VIDEO_CANDIDATE_v1.3.07.06.md) and [hosted acceptance](CHAPTER04_CLASSICAL_COLLAPSE_ACCEPTANCE_v1.3.07.05.01.md). Hosted candidate validation pending; no promotion.

### v1.3.07.06.01 — Franck–Hertz Laboratory Video Acceptance and Integration

**Release summary:** Accept v1.3.07.06 hosted runs 52670799572/52670799588 and artifacts 18207378204/18208720676 (80/80 commands, 120 Chapter 3 cases, 28,684 Rutherford cases, 17 scheduler tests, six actual collapse playback cases, 12 Franck–Hertz candidate fixture cases and exact-source artifact round-trip). Author explicitly approved all five video criteria including embedded playback and captions. Insert the exact approved independent unnumbered Watch after F11 in §4.7, preserve F10/F11, original PDF, classical-collapse assets and predecessor reconstruction. Register exact candidate and accepted source fingerprints and extend source/rendered and contents-layout verification with 12 native Watch fixture cases without changing mandatory invocations. Required reading unchanged; candidate records frozen. See [acceptance record](CHAPTER04_FRANCK_HERTZ_VIDEO_ACCEPTANCE_v1.3.07.06.01.md). Hosted integration validation pending; no production promotion.

### v1.3.07.06.02 — Franck–Hertz Video Layout Correction

**Release summary:** Record partial hosted acceptance of v1.3.07.06.01, runs 52750366333/52750366456 and diagnostic artifact 18241181983: all 80 invocations executed, 79 passed; only native Franck–Hertz Watch layout failed (9.39 px right shift at 390 px). Preserve the exact approved Watch source, candidate and historical reconstruction; append only a video-specific CSS alignment override following the accepted Thomson convention, with independent source and rendered CSS checks. Preserve all 80 comprehensive commands, two-worker schedulers, timeout policies and exact-source promotion safeguards. See [layout correction record](CHAPTER04_FRANCK_HERTZ_VIDEO_ALIGNMENT_v1.3.07.06.02.md). Hosted comprehensive acceptance pending. Focused chapter-development batching is a separate follow-up; no weakening of production gates.

### v1.3.07.06.03 — Chapter-Specific Development Validation

**Release summary:** Record hosted acceptance of v1.3.07.06.02 (runs 52753772698/52753772700; artifacts 18240914716/18242561610; 80/80 invocations, 24/24 Franck–Hertz cases, exact-source round-trip). Add conservative automatic chapter selection from an explicit ancestor commit on focused branches. Only audited Chapter 4 paths may omit the Chapter 3 activity browser suite; unknown/shared/deleted paths select all suites. Retain all scientific, source and rendered checks and the unchanged comprehensive production gate. Hosted planner and timing acceptance pending.

### v1.3.07.06.04 — Executable Presentation Design Contracts

**Release summary:** Record successful hosted focused workflow 52756588261 and diagnostic artifact 18243357164 (artifact contents not independently reviewed). Enforce eight existing figure, video and responsive widget CSS rules in source and rendered checks, retaining the two accepted Watch overrides. Add positive and mutation regression cases without changing CSS, instructional assets or comprehensive manifests. Adopt dependency-driven browser certification as the future production policy; no browser coverage removed in this release.

### v1.3.07.06.05 — Persistent Chapter Certification and Dependency Fingerprints

**Release summary:** Add non-promoting certification primitives, dependency closure, five-group fingerprints and fail-closed receipt verification, with regression tests. Record hosted success of 52756588261 and 52757912904 and diagnostic artifact IDs 18243357164 and 18244900330. No production certifications issued from focused evidence; all 80 invocations retained.

### v1.3.07.06.06.01 — Dependency Inventory Generation

**Release summary:** Record hosted workflow 52759303560 success and artifact 18243609044 (published SHA-256 52a6196db28b21ea0d1d1204a7428a55c8b598d4bf599d5f56e6869b15306a81). Add non-promoting tracked-file inventory, twelve chapter ownership groups, conservative shared dependencies, literal cross-chapter references and exact browser command coverage. Reject incomplete, duplicate and unknown inventory entries. Preserve all 80 invocations.

Next: .06.02 rendered/runtime fingerprints; .06.03 trusted receipts; .06.04 shadow selection; .07 safety acceptance.

### v1.3.07.06.06.02 — Dependency Refinement and Rendered/Runtime Fingerprints

**Release summary:** Record hosted acceptance of workflow 52761913025 and published artifact 18246670155. Add provisional asset/component/metadata classifications, raw rendered byte fingerprints and actual installed Python/Node/Chromium runtime capture. Run full inventory and fingerprint collection in focused integrated builds, retain non-promoting evidence. All dependencies remain conservatively included; every chapter explicitly non-certifiable until consumer discovery and trust lifecycle are complete. Preserve all 80 comprehensive invocations.

### v1.3.07.06.06.03 — Trusted Certification Lifecycle

**Release summary:** Record hosted acceptance of workflow 52763892233 and artifact 18247097300. Retain per-file source and rendered manifests; add offline receipt verification against independently authenticated GitHub run/artifact metadata and protected workflow trust anchors. Reject unresolved dependencies, incomplete coverage, stale fingerprints and non-production provenance. Registry remains empty of production certifications; all 80 invocations retained.

### v1.3.07.06.06.03.01 — Authenticated Evidence Retrieval and Archive-to-Receipt Binding

**Release summary:** Record successful hosted workflow 52765412893 and published artifact 18246199103 digest. Add read-only authenticated GitHub retrieval, pinned workflow blob comparison, archive byte digest verification, bounded in-memory receipt extraction and strict schema tests. No issuance or production gate changes. All 80 invocations retained.

Next: .03.02 dependency completeness and rebuild stability; .03.03 issuance and persistence; .04 shadow validation.

### Corrective commit — v1.3.07.06.06.03.01

Workflow 52767116003 failed source validation on the seven-component VERSION; diagnostic artifact 18247963735 (published SHA-256 2635557bd0091a1010a4da3e2e9ed70c99b72a55d58a94a62b229aa51f60aaa4). Retain VERSION; accept up to seven components, reject eight, retain milestone gates. Correct urllib local import shadowing and add mocked retrieval, token isolation and redirect/provenance tests. No production issuance. Full parser audit limited to inspected files; hosted execution pending.

## Risk-based validation policy (v1.3.07.06.08)

Author-approved replacement of mandatory comprehensive development validation and the experimental certification lifecycle. Suspend certification issuance, rebuild comparison and shadow fingerprint collection; retain historical evidence and tools. Routine audited non-presentation paths run source and scientific checks without browser or build. Audited interactive paths select up to three affected browser suites; unknown, deleted, shared, notebook or mixed broader changes fall back to comprehensive validation. Compare the actual push-before SHA to HEAD, not a permanently accumulating baseline; invalid base falls back to comprehensive. Manual comprehensive dispatch retains all 80 invocations. Production pages workflow and exact-source artifact contract remain unchanged pending the next release's production policy and smoke-test acceptance. No historical certification is used. Static notebook edits are not yet distinguished from presentation edits; this conservative limitation is intentional.

## v1.3.07.06.09 — Applicable browser validation

Workflow 52773679517 passed on 43f6ee80e4f93027aa9441fa11bbba8bcad9f659 in 366 seconds. Routine plain markdown paragraph edits (strict conservative character and cell structure comparison) build and run rendered checks without browser on focused development. Production retains all source/science/rendered checks, exact-source snapshot and same-run artifact verification; audited routine changes run existing shared code-wrap, contents and reading browser suites, affected interactive changes add their suites, unknown changes and manual dispatch run all 20. Existing smoke suites reused rather than introducing a new fixture. Production evidence derives the same applicable browser inventory from the actual event base. No certification processing. Benchmark pending: next routine metadata push should skip build/browser; compare against 366-second comprehensive baseline. This policy supersedes previous mandatory comprehensive browser requirement. Hosted tests pending.

### Hosted routine acceptance and phase closure — v1.3.07.06.09

Workflow 52775606042, job 163351252126, exact commit 83a8b35763f5bd5f8ebfdfb7fcfdde4174a14b14: passed in 128 seconds (14:59:35–15:01:43 UTC). Actual comparison base 8a0eb7df680a54ba1c3a7fb42c7261e7d83830f1; routine scope, zero browser invocations, browser installation skipped, build false, 35/35 scientific invocations passed. Dedicated optimization phase closed by author direction. Production reduced-selection artifact round-trip and actual notebook-prose benchmark remain outstanding, to be checked during normal development before production promotion. Historical certification roadmap suspended; no certification reuse. Preserve all applicable gates.

### v1.3.07.07 — Optional Gustav Hertz historical resource (candidate review opened)

Resume the approved §4.7 historical-resource objective. The previously identified [UCSB remote laboratory resource](https://ilg.physics.ucsb.edu/Courses/RemoteLabs/index.html?linkfile=FH_Remote) is the candidate source, not a verified direct video URL. The earlier audit describes a German-language first-hand account with English subtitles. Exact video identity, creator, runtime, subtitle accuracy, playback, embedding and permission remain unverified; the GitHub-only session cannot independently inspect the external player. Do not embed or integrate unverified media. Proposed optional link-only presentation, subject to author approval after source verification: **Optional historical resource — Gustav Hertz on the Franck–Hertz experiment.** Consider how the historical interpretation of electron energy loss evolved into the modern excitation-energy explanation. Preserve F10/F11, the accepted laboratory Watch, local primary paper, numbering, reading-time estimates and all protected assets. No new mandatory browser suite. Next: verify the actual resource and obtain explicit author approval, or skip this optional item by author decision; then v1.3.08 final chapter/security/hosted review. No deployment or milestone publication.

### v1.3.07.07.02 — Same-repository preview safeguards (inactive prototype)

Use /ModernPhysics/preview/ and a generated-only pages-snapshots branch (production/, preview/, publication.json) after explicit activation. Offline assembly verifies independently anchored manifests, preserves exact production and preview bytes, rejects collisions, missing or tampered inputs and unsafe paths. Shared publication concurrency group: modernphysics-pages-publication; future trusted default-branch publisher must hold this lock across snapshot selection, assembly, deployment and successful snapshot recording. No privileged development execution, external token, release creation or deployment. Focused workflow runs eight offline safety tests. Production deploy job reserves the same concurrency group on this development branch only. No snapshot branch created, no publisher enabled. Activation still requires exact current production bootstrap, durable snapshot write/recovery protocol, trusted artifact retrieval and provenance, cumulative preview selection, preview-only metadata and URL checks, default-branch infrastructure authorization and hosted acceptance. Preserve all existing validation gates and protected assets; no certification development. Reduced production artifact acceptance remains outstanding; push-before is not a substitute for last successful publication base.

### v1.3.07.07.03 — Inactive preview candidate integration

Hosted acceptance of 52779595384 at 40ceb62ba595d63a59bab6ac7f2a61cf774e869f: eight safety tests, 22 planner tests, 80 comprehensive invocations passed in 451 seconds. Candidate packaging reuses integrated HTML, adds preview metadata and limited root-relative URL rewriting; manual candidate dispatch forces comprehensive selection. Local immutable transaction preparation and recovery checks plus trusted API metadata predicate are implemented. No live publisher, durable Git snapshot writes, actual artifact retrieval, cumulative last-preview selection, complete URL/Colab audit or deployment reconciliation yet. These are activation blockers, not accepted capabilities. No production changes or certification revival.

### v1.3.07.07.03 — Trusted publisher utilities follow-up

Workflow 52782033915 on 5ad62bcfaa26c41dc291427e646f8886ebe52761 completed successfully including candidate retention. Add authenticated GitHub API retrieval with digest check, safe ZIP extraction, cumulative Git comparison helper and isolated local generated-only Git snapshot commits. These are offline utilities, not a wired trusted publisher. Remote snapshot persistence, authoritative deployment reconciliation, cumulative planner wiring and full preview URL/Colab verification remain outstanding. No deployment or main changes.


## v1.3.07.07.04 — Trusted Publication Transaction and Recovery (inactive)

Hosted acceptance of 52783603049 at ed0b63d5ae7a783298f9e3e61346abe463c4597b: all 80 comprehensive invocations (12 source, 35 scientific, 13 rendered, 20 browser), 22 planner, 8 safety, 3 integration and 3 trust tests passed. Candidate artifact 18254888332 (SHA-256 a0c9c27dfb49fcd7378527005ec0767c9e4e2039bc2c748c3c766215d1060ebb) and diagnostics 18254288906 retained; archive bytes not independently downloaded in this acceptance. Run elapsed approximately 462 s. New generated-only local bare Git journal uses atomic expected-head updates and immutable pending/final records; unresolved outcomes block replacement, and failed/pending states do not become accepted baselines. Trusted candidate inspection binds authenticated run/artifact metadata to source, exact manifest commands and cumulative scope; no trusted baseline requires comprehensive coverage. Candidate upload includes hidden generated files and a read-only same-run download verifies exact bytes. Extend canonical site-root URL rewriting to native media posters and same-site absolute URLs. Local: 12 new transaction, 22 planner, 8 safety, 3 integration and 3 trust tests pass. Actual remote journal retention, independently authenticated deployment-outcome lookup, complete preview URL/Colab browser audit, production snapshot bootstrap and trusted default-branch coordination remain activation blockers. No live deployment, production changes, certification or new repository. Hosted acceptance of this release pending.

### v1.3.07.07.04.01 — Candidate retrieval correction

- Workflow 52787760839 passed all 80 mandatory invocations but failed immediate name-based artifact download. Candidate 18255628301 was subsequently retrievable; hosted round-trip acceptance remains blocked.
- Use exact upload artifact ID and digest, bounded transient retries, authenticated metadata, token-free signed archive retrieval, safe extraction and existing file-level round-trip verification. No deployment authorization.
- Production bootstrap evidence remains unchanged; historical Pages artifact 18197162870 (workflow 52646799323) is the identified exact production input. Durable retention remains outstanding.

Hosted acceptance required before v1.3.07.07.05. No publication activation.

## v1.3.07.07.05 — Inactive production snapshot bootstrap

- Hosted workflow 52789767837 passed exact-ID candidate retrieval and round-trip verification for commit e7572a0113ef5857b69af746e304df2c0546cb59.
- Retain the pinned historical production Pages archive (18197162870, run 52646799323) and exact extracted bytes with manifest in a separate read-only job. No rebuild or deployment. Retention is time-limited (90 days requested), not a remote Git snapshot journal. Hosted acceptance and trusted default-branch coordinator remain outstanding.


## v1.3.07.07.06 — Trusted publication coordinator rehearsal

- Record hosted acceptance of 52793435475: production artifact 18258079875, 325 files, manifest 4f98492407b402918fa2d0105b40ebe31123f116d18efc41479d2db7ac2e493c, 90-day retention and comprehensive validation success.
- Rehearse exact accepted historical production and preview artifacts, cumulative coverage with conservative full bootstrap, assembly, local Git journal and synthetic recovery. Retain journal and receipt; no actual deployment or remote journal writes. Replace repeated retrieval of expiring original artifact with retained bootstrap input. Hosted verification pending.


## v1.3.07.07.07 — Inactive snapshot persistence safeguards

- Record prior hosted acceptance of workflow 52796076248 and rehearsal artifact 18258618509 (reported independent verification: 652 file hashes, 525 Git objects, 325 production files).
- Add isolated bare-repository transport rehearsal with explicit authorization, exact expected-head lease, parent validation, pending-only bootstrap and recovery. Reject synthetic final states and disable authoritative continuation until trusted deployment evidence is integrated. No network transport or remote ref creation authorized. Hosted tests pending.


## v1.3.07.07.07.01 — Snapshot transport regression correction

- Workflow 52798765103 failed before transport because fixture versions used unsupported chapter zero. Replace fixtures with valid production and development versions; preserve strict identity validation and all six transport scenarios. Independent rehearsal preserved 325 production files. Hosted acceptance pending.


## v1.3.07.07.08 — Permanent snapshot bootstrap

- Record hosted acceptance of workflow 52799311513: all 80 invocations and six transport scenarios passed; 325 production files preserved.
- Author explicitly authorized creation of pages-snapshots only. One-time focused push job after both validation jobs succeed; create-only Git lease, generated-only pending root, remote fetch/fsck and all-file verification. Synthetic final commit is not pushed. No deployment or authoritative outcome. Hosted execution pending.


## v1.3.07.07.08.01 — Snapshot bootstrap permission isolation

- Workflow 52801922926 rejected write permission in focused validation; restore read-only contract unchanged. Separate one-time push workflow waits for successful exact-source focused run and rehearsal, with comprehensive selection forced on authorized transition. Preserve create-only lease and pending-only snapshot verification. Hosted acceptance pending.


## v1.3.07.07.08.02 — Restore guarded push selection

- Hosted runs 52802615467 and 52802615807 blocked bootstrap: explicit comprehensive mode is dispatch-only. Restore manifest-driven push planning and execution, including plan-only before dependency installation. Changed workflow paths trigger comprehensive fallback. Rehearsal preserved 325 production files; security tests passed. Renew one-time bootstrap transition; hosted acceptance pending.


## v1.3.07.07.09 — Authoritative deployment reconciliation safeguards

- Record accepted workflows 52805973682 and 52805973934 (80 invocations, 325 production files), permanent pending snapshot 2be75fcf6f0c4a3a91407bb802152fc42fe76b7e (652 generated files).
- Add inactive read-only reconciliation policy binding pending journal, production manifest, trusted intent and terminal observation identities; reject synthetic, stale, mismatched and ambiguous evidence. Returns proposals only, never authoritative outcomes. Authenticated live Pages reader and durable intent integration remain prerequisites to activation. Register positive and negative tests; hosted execution pending.

## v1.3.07.07.10 — Authenticated Deployment Evidence and Durable Intent (inactive)

- Hosted acceptance of v1.3.07.07.09: workflow 52808641760 at 763edae9647adb8ab17c5812d754612492c2979c passed all 80 invocations (12 source, 35 scientific, 13 rendered, 20 browser), 22 planner and six reconciliation tests. Source 1.05 s, scientific 48.52 s, rendered 1.76 s; two-worker scheduling and clean exact-source report retained. Rehearsal artifact 18264093468 retained; log reports 325 production files and synthetic outcome excluded from publication authorization. Candidate 18264769598 and diagnostics 18265647008 retained; binary archives not independently downloaded in this review.
- Introduce create-only canonical local durable intent and separately bound submission receipt, independently pinned digests, exact pending snapshot/production anchor, trusted publisher source/workflow, run/attempt, artifact ID/digest and distinct generic/native Pages deployment IDs. A missing receipt blocks recovery; the permanent bootstrap head cannot acquire retroactive intent.
- Add authenticated fixed-host GET-only evidence retrieval, no redirects, bounded responses, reject incomplete/paginated/conflicting history and require agreement of generic deployment and native Pages terminal result. Integrate with accepted read-only reconciliation policy; proposal cannot finalize the local rehearsal journal. No live API caller, remote intent store, deployment submission, authoritative finalization or workflow activation.
- Eleven new offline tests and 59 existing local tests passed. Focused hosted acceptance pending. Production and bootstrap workflows, protected instructional assets and comprehensive manifests unchanged. Before activation, verify the future trusted publisher's exact GitHub payload/status contract against real authenticated evidence, supply independently durable trusted storage and digest retention across runners, and implement separately authorized coordinator locking and finalization. No retroactive inference from historical deployment or synthetic records.

### v1.3.07.07.12 — Focused performance

Workflow 52812695101 passed four-worker comprehensive validation. Browser wall time 170.85 s versus 206.29 s; scientific 47.24 s versus 53.46 s. Exact audited Chapter 4 figure paths now select associated browser suites plus shared smoke in focused automatic selection only. Unknown paths and shared infrastructure remain comprehensive. Production and cumulative publisher selection remain conservative. Browser downloads are cached, not rendered HTML or test outcomes. Hosted acceptance and equivalent content-change benchmark pending.

### v1.3.07.07.13 — Inactive trusted publication integration

Record hosted acceptance of 52814283931 at 32daabdb66d977fa3a77ff891a28e882a099fc59: 80/80 invocations, dependency selection, cache initialization and timing diagnostics passed. Warm-cache and reduced-scope performance pending. Add independently anchored checkpoint recovery using existing intent store and authenticated evidence reader; proposals remain non-authoritative. Hosted tests pending. Cross-run remote retention, live API contract and full preview URL/Colab audit remain activation blockers. No snapshot or production changes.

### v1.3.07.07.14 — Portable transaction retention

Accepted workflow 52820971539 at 31d0ea8844cbeeb5ab3b6866d885774c9656de61: 80/80 comprehensive invocations, 12 evidence tests, warm cache hits, 325 production files preserved in rehearsal. Canonical checkpoint/intent/receipt bundle supports recovery into a fresh store after independent bundle and checkpoint digest verification. Remote durable storage transport and live API verification remain blockers; no remote snapshot writes or activation. Hosted regression pending.

### v1.3.07.07.15 — Inactive remote retention transport

Accepted workflow 52822653058 at 04e4c01ec2d7d30814e41e907033e56498e1ffdb: 14 evidence tests, 80 comprehensive invocations and 325 production files preserved. Inactive annotated-tag transport uses atomic create-only refs under preview-retention/, independently pinned tag SHA and bundle/checkpoint digests, exact readback and fresh-client recovery. No tag or branch creation authorized in this release. Mock transport tests pending hosted execution. Live tag API contract, independent anchor custody, tag protection and pre-submission intent retention remain activation blockers.

### v1.3.07.07.16 — Inactive trusted preview publisher and pre-deployment safeguards

- Accept exact-source run 52824241041 attempt 2 at a62ee16328ba56f0a1b074cb00a383812e2d6ff1: all 80 invocations and 15 evidence tests passed; Rutherford failure did not reproduce.
- Add trusted read-only candidate inspection using independently approved commit, run, attempt, artifact ID and SHA-256; require exact 12/35/13/20 command inventories, successful zero-exit stages and clean provenance. Recheck authenticated identity after downloading. No candidate code execution.
- Add isolated coordinator staging with local nonblocking lock, expected-head journal CAS, fixed 325-file production anchor and exact combined inventory. Existing pending or nonempty snapshot remains blocked; no retroactive bootstrap intent or synthetic authoritative continuation.
- Verify independently pinned combined archive digest, strict ZIP/tar member safety and exact per-file inventory before local intent creation. Add separately retained canonical pre-submission intent with candidate approval, create-only preview-intent tag namespace, independently pinned tag and bundle digests and fresh-store recovery. Missing/conflicting intent never permits resubmission. Live retention disabled.
- Add manual, default-branch-only read-only trusted inspection workflow with shared publication concurrency group; no Pages or contents write permissions and no deployment step. Retain existing focused and production gates. Local publisher tests and existing evidence tests pass; hosted acceptance pending.
- Activation blockers remain: resolve permanent pending bootstrap with separately authorized authoritative protocol (never fabricate prior outcome); prove live protected tag transport and independent anchor custody, validate actual combined Pages artifact and authenticated submission/status API contracts, integrate durable remote CAS and trusted finalization, audit preview URLs/media/Colab, authorize default-branch installation without unintended production deployment. No production changes or remote snapshot/tag writes.



## v1.3.07.07.17 — Authenticated hosted rehearsal

Authenticated read-only inspection of the independently pinned accepted v1.3.07.07.16 candidate and isolated offline transaction rehearsal. Add read-only retained intent verification with externally supplied custody and four regression tests. No remote retention creation, authoritative finalization or publication. Live custody and pending bootstrap resolution remain blockers. Hosted acceptance pending.


## v1.3.07.07.17.01

Live rulesets 30925886 and 30926023 verified active with no bypass. Add exact-candidate continuous nonpublishing rehearsal, native Pages artifact readback, protected rehearsal tag and separate hosted recovery. External custody confirmation, duplicate/mutation rejection, bootstrap evidence and main installation remain gates. No deployment permission.


## v1.3.07.07.17.02

Restore focused-development.yml byte-for-byte to accepted .17 read-only workflow. Separate privileged retention into manual main-only workflow with protected environment prerequisite, exact independently approved validation candidate, native artifact metadata checks before/after download, atomic absent-ref lease and fresh pending-state verification. No default branch installation, bootstrap resolution or live retention authorized by this commit itself. Hosted acceptance pending.


## v1.3.07.07.17.03

Bind live transaction to operator-approved candidate, remove hardcoded live candidate dependency, separate native archive readback from remote retention, and exercise actual native Pages archive in a read-only one-time hosted job using accepted .02 candidate. Main installation and permanent bootstrap remain blocked pending verified administrative and deployment evidence. No remote writes in development.


## v1.3.07.07.17.04

Restore accepted .02 focused workflow byte-for-byte; all eight prohibited strings and four required strings checked before commit. Separate read-only native rehearsal on isolated push waits for exact successful focused run, verifies candidate metadata and all 80 commands via existing inspection, stages same candidate, uploads native artifact and reads back exact bytes. Automatic discovery is rehearsal evidence, not independent operator approval for privileged retention. No main changes or deployment.


### v1.3.07.07.18 — Preview Build Fast Track (candidate)

Author explicitly approved milestone-only production promotion and the revised preview-first roadmap. Consolidated PR #13 review: exact head e8b015f1bf154cf869952bbf429d099c348a1401, base a42408a51025cc89f7e0b27336cf4ae2128bb510, six files, executable 52891261554 (63 + 17 passed), operational 52891261757 (both jobs passed), comprehensive 52891556192 (60 preflight exits zero and 20 browser suites, build successful; Configure Pages, Pages upload, deploy and milestone skipped). Custody artifacts 18298649099 and 18299632626; hosted download digests agree with upload and artifact metadata. Independent administrative custody and GitHub-native live lease/atomic enforcement remain open and are not waived. No independent external ZIP-byte hash claimed. Main, journal and retention refs unchanged; production workflow disabled at consolidated review. PR #13 remains open and unmerged.

Prepare the first downloadable integrated author-review HTML on an isolated `development/focused/preview-fast-track` branch based on the exact development roadmap parent c6e7e73c21925a9f2e1bd227a154308adf55b375. Reuse existing read-only focused runner, original manifests, exact-source isolated build and same-run artifact retrieval; force all 80 invocations on this branch irrespective of push-before classification. Only on this branch, require full canonical stage inventory, successful zero exits, exact clean tree, artifact upload and readback, and convert generated site-root preview links to portable relative links and ModernPhysics Colab launch links to the tested commit. Keep source notebooks and accepted assets byte-identical. Existing workflow's historical publication-rehearsal job and one-time bootstrap/native rehearsal workflows are exact-branch gated and therefore not invoked. No trusted publication approval or branch allowlist changes; the candidate is a downloadable author-review artifact, not a public URL or production input. Existing non-preview development behavior and all comprehensive manifests remain unchanged. Public VERSION unchanged; existing development VERSION stays 1.3.07.07.17.04, while the candidate is identified by exact commit and this release record. Hosted build/round-trip acceptance pending. Do not merge, activate publication, resolve journal, deploy or hand off.

**Hosted trigger correction:** the existing Focused development validation workflow (473762533) was found manually disabled. Leave it disabled and restore its YAML without changes. The new `preview-fast-track.yml` entry point runs only on the isolated exact branch, using existing focused runner, tests, caches and artifact helpers; no dispatch, production or elevated authorization. The same six-file net scope is retained, substituting this narrowly scoped workflow for the proposed change to the disabled workflow. The normal fast-forward trigger commit did not produce a run while the old workflow was disabled.


### v1.3.07.07.19.09 — Permanent development acceptance

PR #19 installed at main `ddbeb4d4cfd94ef96cde8ef64a16009278c571a6` after hosted run 53037059011 and 80/80 invocation reconciliation. Automatic publication remains disabled (repository variable absent, author confirmed). This documentation-only commit requests the first non-publishing permanent-development candidate build. Hosted acceptance remains pending. Preserve recovered journal `7beca31d322e9efa5beb053ae253a53c9b17046e` and all nine protected evidence tags; no production instructional promotion or branch retirement is authorized by this build.


### First controlled automatic preview publication

Author accepted permanent-development run 53042998373, candidate 18362212858, all 80 invocations and 327 candidate fingerprints. Author confirmed MODERNPHYSICS_AUTOMATIC_PREVIEW=enabled and saved main-only github-pages environment protections. This documentation-only push authorizes one routine preview publication; preserve 325 production fingerprints, nine historical evidence tags and milestone-only production policy. Operational acceptance remains pending; do not redeploy on failure or retire branches during this test.


## v1.3.08 — Final Chapter 4 acceptance review

Author approved .20.03; see [final acceptance record](CHAPTER04_FINAL_ACCEPTANCE_v1.3.08.md) for exact hosted evidence, open security gates and deferred hygiene/validation optimization. Instructional acceptance complete; milestone readiness conditional.


## v1.3.09.02 — Security reconciliation

See SECURITY_RECONCILIATION_v1.3.09.02.md. Authoritative main correction retained; offline fixture prepared, execution and current security evidence pending. Legacy retirement proposals only.


## v1.3.09.06–07 — Optimization closure and local activation

Author approved hosted run 53068500035, corrected Chapters 5/6 fixtures, 151 offline tests, all comprehensive checks and 78.24% combined validation savings. Closure commit 81408fc8457874b93f1592c45d8a823cf41466da. Author approved local procedural activation; see LOCAL_DEVELOPMENT_VALIDATION_v1.3.09.07.md. Hosted preview and trusted publisher unchanged. Next read-only repository hygiene/security review, explicit retirement approvals, final comprehensive milestone acceptance and v1.4.00 consolidation. No production promotion authorized.


## v1.3.10 — Partial hygiene reconciliation

See REPOSITORY_HYGIENE_v1.3.10.md. All 14 review heads reachable from main; branch deletion unavailable and reference audit incomplete. Two divergent development workflow files aligned to authoritative main. Security and conditional retirement remain pending. No deployment or milestone promotion.


## v1.3.10 closure / v1.3.11 proposed acceptance

Author deferred optional branch and legacy dependency retirement until after v1.4.00; retain all refs and files. Two operational branch dependencies and incomplete reference audit recorded in REPOSITORY_HYGIENE_v1.3.10.md. Next: MILESTONE_ACCEPTANCE_PLAN_v1.3.11.md, current security evidence and exact nonpublishing comprehensive validation. No production promotion authorized.


## Historical installation record from main (superseded)

### v1.3.07.07.19.08 final installation candidate

PR #15 is the final installation review boundary. The last concrete adapter
checkpoint (8242ec14df022ff5463de53a187f0210b44520b2, run 53008689824)
passed 71 targeted and 63 retained installation tests. The final candidate
adds precise repository authorization, authenticated runtime checkout gating,
and a permanent read-only comprehensive PR `build` check, without enabling
the old production workflow. This does not authorize any actual transaction.
See [the final installation checklist](LIVE_ACTIVATION_v1.3.07.07.19.08.md)
for exact approval, environment, custody, installation, and operational steps.
No additional development releases, remote rehearsals, or framework expansion
are planned. Close this release through explicit author-authorized installation,
disposition, and first preview acceptance, not through more preparation releases.
