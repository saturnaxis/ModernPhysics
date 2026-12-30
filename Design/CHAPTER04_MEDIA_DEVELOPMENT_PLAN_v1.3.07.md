# Chapter 4 media development plan — v1.3.07

## Authorization and baseline

The author explicitly approved all seven developments following the read-only audit of the deployed [Structure of the Atom](https://saturnaxis.github.io/ModernPhysics/Chapter_4/structure-of-the-atom.html) page; additional directions: none. This authorizes developing candidates, not automatic publication of a candidate, changing accepted artwork, revising scientific prose, changing assignments, or deploying. Use Instant only. No consolidation or agentic handoff.

Baseline: v1.3.06.10.01; all 166 protections, 11 original figure entries, seven worked questions, three in-class exercises, six homework problems, existing Python checks, reading-time banner, historical references (including the local Franck–Hertz paper), accepted artwork, Chapter 3's 51 protections, other chapters and strict CI gates remain intact. The deployed page observed in the audit still displayed earlier F09–F11 presentations; do not use that snapshot as an exact source baseline or hosted acceptance evidence. The source archive, accepted registries and design principles control. No media candidate or notebook edit is included in this planning release.

## Release sequence and dependencies

Each candidate is independently reviewable. Each .01 integration is a distinct release requiring explicit acceptance of that exact candidate with no unresolved revisions; if revisions are requested, allocate and document further candidate/integration subreleases before promotion. Do not proceed on assumed approval or merge integration with candidate development. Keep the existing version/patch sequence and record author versus hosted acceptance separately.

| Candidate release | Acceptance/integration release | Approved development | Intended placement |
|---|---|---|---|
| v1.3.07.01 | v1.3.07.01.01 | Existing video presentation standardization | §4.1, existing Thomson video |
| v1.3.07.02–v1.3.07.02.01 | v1.3.07.02.02 (closed, not integrated) | Franck–Hertz experiment interactive — skipped by author | §4.7, F11 stays static |
| v1.3.07.03 | v1.3.07.03.01 | Rutherford scattering detector interactive | §4.2, F05 static-first tab proposal |
| v1.3.07.04 | v1.3.07.04.01 | Moseley experimental data interactive | §4.6, F09 static-first tab proposal |
| v1.3.07.05 | v1.3.07.05.01 | Classical atomic collapse Manim animation | §4.3, after the classical radiative-instability paragraph |
| v1.3.07.06 | v1.3.07.06.01 | Franck–Hertz laboratory demonstration video | §4.7, following F11 |
| v1.3.07.07 | v1.3.07.07.01 | Optional historical video featuring Gustav Hertz | §4.7, separate optional historical resource |
| v1.3.08 | Separate corrective subreleases as needed | Final chapter/hosted/security verification and milestone readiness | All Chapter 4 and regression suite |
| v1.4.00 | Explicit separate author authorization | Chapter milestone consolidation | Not authorized by this plan |

All three interactives are planned as local, standalone, no-kernel HTML candidates. Author review must include actual previews and the exact proposed integration presentation, not just a checklist. Each animation deliverable must include actual rendered preview, poster and reproducible offline scene source; if renderer unavailable, report limitation and obtain a real render before acceptance. For videos, verify source, identity, availability, embed permission/behavior, language/captions, accessibility, duration, scientific suitability and focused prompt before approval; no download/rehosting absent rights. If a video fails, present alternatives and request approval rather than silently substitute.

## Candidate specifications and acceptance criteria

### v1.3.07.01 — Thomson video presentation
Existing raw iframe: YouTube JUJPyQtoB5E (first markdown cell). Convert only this existing video to the established local course video presentation pattern (inspect Chapter 3 and current MyST infrastructure; reuse supported responsive markup and Watch convention, no book-wide CSS rewrite). Retain original instructional context, and explicit creator citation and fallback link once verified. Candidate preview only. Acceptance: correct original video and credit, short focused prompt, responsive containment, accessible title/keyboard behavior/fallback and dark/light compatibility. Verify playback/embed permission; do not claim playback was tested until observed. Integrate only approved presentation.

### v1.3.07.02 — Franck–Hertz interactive
Goal: connect accelerating voltage, discrete energy losses and current collection. Proposed F11 tabs: accepted historical graph first, Interactive second; preserve F10 apparatus exactly and retain local primary PDF/credit. Use a schematic tube and representative electron motion, acceleration/retarding voltage, excitation threshold near 4.9 eV, kinetic-energy readouts, number of representative inelastic collisions, play/pause and reset. Treat excitation as loss to a mercury atom, not electron capture or proof of literal first excited-state identification; electrons can transfer small energy elastically. Clearly state model assumptions (idealized field/initial energy, fixed excitation loss, simplified collisions, no detailed cross sections/contact potentials unless justified); explicit retarding threshold and nonnegative energy, separate illustrative current curve from the 29 original digitized markers. Do not tune fictitious measurements to historical data. Provide voltage sweep and compare periodicity, not absolute current calibration. Test subthreshold behavior, energy conservation per event, repeated excitation spacing, retarding threshold, reset, reproducibility, and visible differentiation between simulation and measurement. Author approval: model/assumptions, geometry, controls, readouts, measured-versus-model distinction, layout/accessibility.

### v1.3.07.03 — Rutherford detector interactive
Goal: distinguish single-track scattering (existing F04) from detector counts (F05). Preserve F04 interactive exactly; F05 accepted annulus artwork remains static first. Proposed controls: detector angle/finite acceptance, kinetic energy, target material (correct Z AND number density, vetted presets), thin foil thickness; fixed or explicit detector distance and incident count. Show detector position, angular distribution (log scale where useful), count density versus finite angular-bin counts and cumulative fraction, with units and assumptions. Use the verified repulsive Rutherford reference where applicable. Use solid-angle weighting for integration: dσ/dΩ = (k Z1 Z2 e²/(4K))² csc⁴(θ/2); cumulative σ = π b² with b = k Z1 Z2 e²/(2K) cot(θ/2). Restrict nonzero angle, thin-target regime and valid bins; do not report unphysical probabilities or conflate counts per area with total counts. Finite bin requires azimuth coverage or explicit detector geometry; ring counts are not small-detector counts. Test analytic ratios, bin integral vs cumulative difference, area conversion, material density, bounds and reset. Author approval: geometry and distinction between quantities, physics and support range, controls/readouts, responsive presentation. Do not solve assigned Rutherford problems via presets.

### v1.3.07.04 — Moseley data interactive
Goal: investigate empirical linearity of sqrt(frequency) with Z and distinguish measured values from approximate laws. Proposed F09 tabs: accepted graph first, Interactive second. Reuse the exact checked-in original 92 observations and their provenance; no fabricated points, no changes to historical CSV or accepted figure. Series selector; frequency/square-root-frequency axes; inspect markers and units; optional approximate K-alpha/L-alpha references; identify gaps as gaps, not measurements or automatically computed answers to assigned missing-element predictions. Explain screening approximation and valid domain; use only scientifically appropriate family equations. Verify all observation counts/identity/unit conversions, transforms and inverse transforms, line selection, reference curves, no fabricated measurements, keyboard access, reset. Author approval: dataset identity and attribution, scale/units/series, data-versus-theory distinction, assignment integrity, layout/accessibility.

### v1.3.07.05 — Classical atomic collapse
Goal: motivate Bohr assumptions by showing instability of a radiating classical orbit. 20–30 s target duration, offline Manim; beginning quasi-circular orbit, radiation, decreasing mechanical energy/radius, collapse cue. Label historical classical model, illustrative magnified geometry/time, not real measured electron trajectory or Bohr orbit. Prefer quantitatively consistent idealized circular orbit under quasi-static Larmor energy loss; specify validity limits near final plunge, do not pretend classical trajectory applies at arbitrarily small radii. If animation uses prescribed illustrative motion, label explicitly rather than claim numerical prediction. Preserve source narrative; model-specific assumptions in candidate notes. Provide scene source, poster, actual MP4, render environment, provenance, accessible label/fallback, media dimensions/frame/time checks; no normal-book-build rendering. To avoid renumbering F01–F11, propose a standalone accessible unnumbered video under §4.3 unless a new numbered placement is separately approved. No auto-play; pause/replay, optional transcript or concise text equivalent. Author approval: scientific consistency, sequence, typography/labels, timing, poster/media accessibility and placement.

### v1.3.07.06 — Franck–Hertz laboratory video
Candidate: [Quantum Physics Laboratory, University of Valencia, Franck-Hertz Experiment](https://www.youtube.com/watch?v=aFLnOglBxDk); [institutional description](https://www.uv.es/uvweb/departamento-fisica-teorica/es/departamento-fisica-teorica/video-franck-hertz-experiment-laboratori-fisica-quantica-universitat-valencia-1285858344244/Novetat.html?id=1286060269625). Prior audit verified institutional description, not playback. Watch prompt: focus on applied voltage, collector current and spacing of successive minima as an excitation-energy measurement. Separate standard Watch presentation below F11; preserve local original paper and historical graph. Author approval: verified identity, appropriate actual content, focused prompt/credit, playback/fallback, responsive accessibility.

### v1.3.07.07 — Optional historical Gustav Hertz video
Candidate source: [UCSB Physics Franck–Hertz remote laboratory resource](https://ilg.physics.ucsb.edu/Courses/RemoteLabs/index.html?linkfile=FH_Remote), which describes a first-hand German-language account with English subtitles. Prior audit did not confirm the exact hosted video ID, audio/subtitle tracks, runtime or embedding. Resolve exact video and creator/provenance, check English subtitles, playback and permission before building the candidate. A link-only optional historical resource is acceptable if embedding cannot be verified and author approves. Label optional, no reading-time inflation or forced playback; contextual prompt on historical interpretation and evolution of atomic theory. Do not present historical ionization terminology as modern physics. Author approval: identity/provenance, language/subtitles and accessibility, historical relevance, optional presentation. No replacement by an unrelated video.

## Shared implementation and protection contract

- Static-first native tabs should extend, not replace, the existing accepted figures. One original figure number, identifier, caption and attribution; exact SVG/PNG bytes, intrinsic aspect ratio, accessible alt, source links and local paper retained. Current F05, F09 and F11 presentation-block fingerprints and checker source are protected too. During candidate development they remain byte-for-byte unchanged. At integration, require explicit figure-specific approval of proposed tab markup, archive exact old presentation block and checker bytes as protected historical evidence, preserve original hash and acceptance record, add active presentation hash and checks for both historical and active states. Update only authorized active presentation assertions; keep or strengthen all original semantic, asset, numbering, caption, source and responsive guarantees. Never just overwrite a hash or remove a gate to make a changed presentation pass. If preservation cannot be demonstrated, keep the interactive separate or request author decision. No changes to F04 or unaffected registries.
- Use the existing 78/2/20 graph–gap–control layout, graph-centered compact controls, 16 pt scientific typography baseline, reset, keyboard/focus, visible label/readout, responsive same-origin iframe resizing on activation, accessible title, direct fallback link, light/dark compatibility and mobile stacking. Do not change production CSS unless necessary, separately scoped and reviewed. Avoid decorative filler, unnecessary breaks, extra roadmap text or duplicated Chapter 3 hydrogen spectral activity.
- For each candidate: versioned standalone preview and candidate registry; exact source and data, model assumptions, numerical reference checks, deterministic generation where relevant, accessible visual acceptance checklist. Use JavaScript vs independent Python reference or analytically derived fixtures where justified. No student-facing code or analytical work may be replaced by an answer calculator. Retain Colab-only workflow, all seven worked questions and nine assignments, historical reference links and reading metadata. Optional media must remain outside required reading-time estimates; verify existing counting policy at integration.
- For each accepted integration: byte-for-byte promote approved candidate; record explicit feedback and version, new asset/source/presentation fingerprints, unchanged-asset checks, active tab/iframe/media paths, browser verification across desktop/tablet/phone, light/dark, 100% and 120% (including contract's broader zoom checks as applicable), no clipping/hidden controls, stable intrinsic geometry. Keep existing 166 and subsequent cumulative requirements with historical proof intact; add strict source, rendered and browser gates without weakening or suppressing any prior gate. Separate local versus hosted evidence.
- Media assets that require external video playback should include source attribution, fallback link, title, captions/transcript availability or equivalent summary, no autoplay, and verified responsive aspect ratio. No arbitrary download or untrusted TIFF/ImageMath processing. Preserve all current dependency constraints and audit requirements. No external video playback or Manim render was attempted by this planning release.
- When delivering each subrelease, update VERSION, CHANGELOG, development map and verification/acceptance records; provide incremental ZIP relative to its immediately preceding baseline. Explicitly record local environment limitations and pending hosted acceptance, not simulated success.

## Excluded and final milestone prerequisites

No additional hydrogen spectral-series interactive (Chapter 3 already covers it), no redundant F06/F08 interactive, no correspondence-principle activity beyond the seven approved items, no MIT supplementary video integration (not in approved scope), no scientific corrections unless separately approved. No assignment solutions published. The final v1.3.08 stage must obtain hosted logs, confirm all cumulative protections, full book/reading metadata/Colab and responsive/media tests, review dependency/security advisory status and fix the documented milestone audit printf issue with a nondeploying fixture, then seek author milestone authorization. Existing security gate remains unchanged at v1.3.07. Outstanding Pillow ImageMath alert is not dismissed; see SECURITY_EXPOSURE_v1.3.06.09.md and SECURITY_AUDIT_v1.3.06.08.04.md. Do not consolidate or deploy.

### Candidate progress — v1.3.07.01

See [Thomson candidate audit](CHAPTER04_THOMSON_VIDEO_CANDIDATE_v1.3.07.01.md) and exact proposed snippet/standalone preview. Original identity and 2:16 runtime verified; watch player stalled, direct embed returned configuration error 153. Playback, full content review, caption quality and hosted responsive verification remain pending. Author acceptance and successful live media verification are prerequisites to integration; all subsequent planned slots remain unchanged.

### Integration progress — v1.3.07.01.01

All five author criteria approved with no revisions, including embedded playback and captions. The exact Watch presentation is integrated; prior independent local playback limitation remains recorded. See [acceptance record](CHAPTER04_THOMSON_VIDEO_ACCEPTANCE_v1.3.07.01.01.md). 177 cumulative protection requirements; actual hosted build and native responsive verification pending. Next v1.3.07.02 Franck–Hertz interactive candidate, with existing F10/F11 assets protected.

### Candidate progress — v1.3.07.02

[Franck–Hertz interactive candidate and author checklist](CHAPTER04_FH_INTERACTIVE_CANDIDATE_v1.3.07.02.md): standalone offline candidate with idealized quantized energy loss, collection fraction, representative electron, separate original 29 historical markers, controls and exact proposed F11 tabs. Author approval and independent hosted browser verification pending; all 177 protections and notebook bytes unchanged. Next v1.3.07.02.01 only after approval.

### Candidate revision — v1.3.07.02.01

Author requested simplification and combining graphs; see [revised candidate](CHAPTER04_FH_INTERACTIVE_COMBINED_v1.3.07.02.01.md). Two independent labeled y-axes, one voltage axis, compact representative readout and fewer controls; exact model, data and proposed F11 integration block retained. The previously planned .02.01 integration is reassigned to candidate revision; reserve .02.02 for acceptance/integration after explicit revised candidate approval. Subsequent roadmap unchanged.

### Candidate closure — v1.3.07.02.02

Author directed that the Franck–Hertz interactive be skipped because the collector model does not match historical current sufficiently to convey a useful lesson. See [disposition](CHAPTER04_FH_INTERACTIVE_DISPOSITION_v1.3.07.02.02.md). No integration or further candidate revisions. F10/F11 remain the accepted static figures; preserve the primary paper and both candidate histories. Previously planned integration slot is used for documentation-only closure. Later approved Franck–Hertz laboratory and optional historical video developments remain distinct and unchanged. Next v1.3.07.03 Rutherford detector candidate, only on author request.

### Candidate progress — v1.3.07.03

See [Rutherford detector candidate and checklist](CHAPTER04_RUTHERFORD_DETECTOR_CANDIDATE_v1.3.07.03.md). Full 10° ring rather than point detector, simple four controls, fixed incident count and radius, log count graph, exact finite-angle integration and independent tests. Original F04/F05, 177 protections and all instructional content unchanged. Author acceptance and hosted browser verification pending. Next v1.3.07.03.01 only after explicit approval.

### Candidate revision — v1.3.07.03.01

Author requested target foil toggle using only atomic symbols, above Detector angle. [Revised candidate](CHAPTER04_RUTHERFORD_DETECTOR_TOGGLE_v1.3.07.03.01.md) implements Au/Pt/Ag native radio group with no dropdown, preserving original model, existing candidate and exact proposed F05 tabs. Integration slot moved to v1.3.07.03.02, only after explicit approval. Other roadmap entries unchanged.

### v1.3.07.03.02 — Rutherford detector acceptance and integration

Author explicitly approved revised v1.3.07.03.01, including symbol-only target toggle and placement. [Acceptance and integration record](CHAPTER04_RUTHERFORD_DETECTOR_ACCEPTANCE_v1.3.07.03.02.md). Exact accepted HTML and proposal promoted to F05 static-first native tabs; all 177 prior protections retained, additional active protection and rendered/browser verification gates. Hosted verification pending. Next v1.3.07.04 Moseley experimental data interactive only on request. No deployment, consolidation or handoff.

### v1.3.07.04 — Moseley experimental data interactive candidate

[Candidate preview, scientific design and acceptance checklist](CHAPTER04_MOSELEY_INTERACTIVE_CANDIDATE_v1.3.07.04.md). All 92 historical observations, frequency/√frequency axis toggle, spectral-line and measured-point selection, optional alpha-law guides with no missing-element predictions. Exact notebook, accepted F09 and cumulative protections retained. Author explicitly requested removal of standalone Franck–Hertz source-test workflow invocation after a missing-file error; exact protected source included as recovery copy. Integration reserved for v1.3.07.04.01 after explicit author approval; hosted verification pending. No deployment, consolidation or handoff.

### v1.3.07.04.01 — Moseley math typography refinement

Author requested fully typeset radical and hertz exponent. Revised offline candidate uses MathText vector outlines of LaTeX math expressions for the frequency labels, scale buttons and root readout. Exact model, original candidate and F09 tab proposal retained; no integration. Revised acceptance/integration reserved for v1.3.07.04.02 after explicit approval.

### v1.3.07.04.02 — Moseley interactive acceptance and integration

Author approved all five criteria and revised math typography. [Acceptance and integration record](CHAPTER04_MOSELEY_INTERACTIVE_ACCEPTANCE_v1.3.07.04.02.md). Exact candidate HTML and tab proposal promoted to Figure 4.9, preserving all 200 inherited protections and scientific content. New integrity and rendered/browser checks; hosted verification pending, including prior missing Franck–Hertz dependency recovery. Next v1.3.07.05 classical atomic collapse Manim animation only on request. No deployment, consolidation or handoff.

### v1.3.07.04.06 — Deployment eligibility correction

The v1.3.07.02.02 rejection remains authoritative. Its instruction to retain runtime regression invocations is superseded: rejected candidate runtime tests and assets are removed, with external archival evidence and protected historical fingerprints retained. F10/F11 and separate video plans remain unchanged.

### Classical atomic collapse disposition — v1.3.07.05.01

Author accepted corrected v1.3.07.05 candidate; integrate as an independent unnumbered Watch activity in §4.3. Protect the exact notebook, scene, video, poster and presentation. See CHAPTER04_CLASSICAL_COLLAPSE_ACCEPTANCE_v1.3.07.05.01.md. Hosted comprehensive validation remains required before subsequent media work.

### Franck–Hertz laboratory video disposition — v1.3.07.06

Classical-collapse integration hosted acceptance complete; author-approved assets and histories preserved. University of Valencia institutional description and catalogue point to the original video aFLnOglBxDk (8:18); original player and English auto-generated CC metadata observed, but actual playback stalled and caption accuracy, audio/footage and embedded playback are unverified. Standalone excluded candidate, exact Watch snippet, provenance registry and five explicit author acceptance criteria: see CHAPTER04_FRANCK_HERTZ_VIDEO_CANDIDATE_v1.3.07.06.md. No Chapter 4 changes, no integration or author acceptance. .06.01 only after author approvals and resolution of playback/accessibility; preserve historical reconstruction and all F10/F11/primary reference protections.

### Franck–Hertz laboratory video acceptance — v1.3.07.06.01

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

### v1.3.07.06.06.02 — Dependency Refinement and Rendered/Runtime Fingerprints

**Release summary:** Record hosted acceptance of workflow 52761913025 and published artifact 18246670155. Add provisional asset/component/metadata classifications, raw rendered byte fingerprints and actual installed Python/Node/Chromium runtime capture. Run full inventory and fingerprint collection in focused integrated builds, retain non-promoting evidence. All dependencies remain conservatively included; every chapter explicitly non-certifiable until consumer discovery and trust lifecycle are complete. Preserve all 80 comprehensive invocations.

### v1.3.07.06.06.03 — Trusted Certification Lifecycle

**Release summary:** Record hosted acceptance of workflow 52763892233 and artifact 18247097300. Retain per-file source and rendered manifests; add offline receipt verification against independently authenticated GitHub run/artifact metadata and protected workflow trust anchors. Reject unresolved dependencies, incomplete coverage, stale fingerprints and non-production provenance. Registry remains empty of production certifications; all 80 invocations retained.

### v1.3.07.06.06.03.01 — Authenticated Evidence Retrieval and Archive-to-Receipt Binding

**Release summary:** Record successful hosted workflow 52765412893 and published artifact 18246199103 digest. Add read-only authenticated GitHub retrieval, pinned workflow blob comparison, archive byte digest verification, bounded in-memory receipt extraction and strict schema tests. No issuance or production gate changes. All 80 invocations retained.

## Risk-based validation policy (v1.3.07.06.08)

Author-approved replacement of mandatory comprehensive development validation and the experimental certification lifecycle. Suspend certification issuance, rebuild comparison and shadow fingerprint collection; retain historical evidence and tools. Routine audited non-presentation paths run source and scientific checks without browser or build. Audited interactive paths select up to three affected browser suites; unknown, deleted, shared, notebook or mixed broader changes fall back to comprehensive validation. Compare the actual push-before SHA to HEAD, not a permanently accumulating baseline; invalid base falls back to comprehensive. Manual comprehensive dispatch retains all 80 invocations. Production pages workflow and exact-source artifact contract remain unchanged pending the next release's production policy and smoke-test acceptance. No historical certification is used. Static notebook edits are not yet distinguished from presentation edits; this conservative limitation is intentional.

### Hosted routine acceptance and phase closure — v1.3.07.06.09

Workflow 52775606042, job 163351252126, exact commit 83a8b35763f5bd5f8ebfdfb7fcfdde4174a14b14: passed in 128 seconds (14:59:35–15:01:43 UTC). Actual comparison base 8a0eb7df680a54ba1c3a7fb42c7261e7d83830f1; routine scope, zero browser invocations, browser installation skipped, build false, 35/35 scientific invocations passed. Dedicated optimization phase closed by author direction. Production reduced-selection artifact round-trip and actual notebook-prose benchmark remain outstanding, to be checked during normal development before production promotion. Historical certification roadmap suspended; no certification reuse. Preserve all applicable gates.

### v1.3.07.07 — Optional Gustav Hertz historical resource (candidate review opened)

Resume the approved §4.7 historical-resource objective. The previously identified [UCSB remote laboratory resource](https://ilg.physics.ucsb.edu/Courses/RemoteLabs/index.html?linkfile=FH_Remote) is the candidate source, not a verified direct video URL. The earlier audit describes a German-language first-hand account with English subtitles. Exact video identity, creator, runtime, subtitle accuracy, playback, embedding and permission remain unverified; the GitHub-only session cannot independently inspect the external player. Do not embed or integrate unverified media. Proposed optional link-only presentation, subject to author approval after source verification: **Optional historical resource — Gustav Hertz on the Franck–Hertz experiment.** Consider how the historical interpretation of electron energy loss evolved into the modern excitation-energy explanation. Preserve F10/F11, the accepted laboratory Watch, local primary paper, numbering, reading-time estimates and all protected assets. No new mandatory browser suite. Next: verify the actual resource and obtain explicit author approval, or skip this optional item by author decision; then v1.3.08 final chapter/security/hosted review. No deployment or milestone publication.

### v1.3.07.07.04.01 — Candidate retrieval correction

- Workflow 52787760839 passed all 80 mandatory invocations but failed immediate name-based artifact download. Candidate 18255628301 was subsequently retrievable; hosted round-trip acceptance remains blocked.
- Use exact upload artifact ID and digest, bounded transient retries, authenticated metadata, token-free signed archive retrieval, safe extraction and existing file-level round-trip verification. No deployment authorization.
- Production bootstrap evidence remains unchanged; historical Pages artifact 18197162870 (workflow 52646799323) is the identified exact production input. Durable retention remains outstanding.

Hosted acceptance required before v1.3.07.07.05. No publication activation.
