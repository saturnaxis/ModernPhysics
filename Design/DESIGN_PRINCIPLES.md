# ModernPhysics development principles

- Preserve the author's concise scientific voice and historical/experimental
  emphasis. Correct spelling and basic grammar without rewriting surrounding
  text. Log specific scientific corrections separately with rationale.
- **Science-change authorization.** Do not implement scientific, mathematical,
  numerical, notation, or pedagogical/model changes without explicit author
  approval of the specific proposed correction. A reference-text comparison
  is evidence for a proposal, not authorization. For typo-only releases,
  preserve equations, numerical values, assumptions, figures, executable code
  and existing examples; record any scientific concerns separately without
  applying them.
- Target junior physics majors transitioning to advanced coursework.
  No unnecessary chapter roadmap or end-of-chapter additions.
- Follow Chapter 2 and Preamble/HW_template for example and assignment formatting:
  bold blockquote question, named example, collapsed worked solution using
  Introduction, Methodology, Results and Discussion, Conclusion; symbolic before
  numeric, units, physical interpretation, Python verification where useful.
  In-class and homework sections separate; no public homework solutions.
- **Narrative scientific exposition.** Worked solutions model an accessible
  scientific argument of the kind used in Physical Review D, Physical Review
  Letters and AAS journals, at the level of a junior physics major. Introductions
  motivate a physical question or test, methods explain why the chosen model and
  assumptions are appropriate, and results develop a connected mathematical
  argument with definitions, meaningful intermediate steps and interpretation.
  Conclusions connect findings to the question and provide a specific physical
  check or limitation. Use complete sentences and natural transitions between
  equations; integrate comparisons, units and experimental context where useful.
  Do not merely announce formulas, narrate obvious algebra, impose repeated
  sentence patterns, or repeat the same result as filler. Keep symbolic reasoning
  before numerical substitution; retain the four instructional headings in
  worked solutions as a scaffold, not as a reason to divide tightly connected
  reasoning artificially. Ordinary homework may use connected paragraphs without
  labeled sections, as the PHYS 321 homework template specifies. The template's
  minimum prose expectations model substantive argument, not a word-count target.
  Preserve the original authorial voice, question wording, mathematical rigor,
  historical references, figures and existing useful computational verification.
  Do not require research-journal jargon or unsupported claims of precision.
- **Instructional refinement vs scientific correction.** Worked examples may
  be substantively reorganized to meet PHYS 321 narrative expectations,
  including question wording, symbolic-to-numeric reasoning and explanatory
  intermediate steps, without altering the underlying physical problem.
  Specific author approval is required before changing physical assumptions,
  scientific conclusions, numerical inputs/results or physical models.
- **Python as numerical verification.** Keep worked-example Python a concise
  variable-based calculator of the analytical result, using meaningful names,
  constants and units. Do not expand simple checks into programming exercises;
  avoid unnecessary loops, functions, assertions, plots or abstractions.
  Keep calls and assignments on single physical source lines when feasible;
  do not force 80-character wrapping. Offer a compact accessible icon-only
  visual word-wrap toggle next to the copy button. Persist the reading
  preference across chapters, preserve source/copy text and allow horizontal
  scrolling when unwrapped. Wrap according to available width, not a fixed
  character count. Prefer visual breaks at outer argument separators and
  retain a short, indented continuation with a few complete parameters.
  Follow IntroPhysics v1.2.10.06.04: prefer the penultimate fitting separator
  when the first line fills at least 75% of its available width; otherwise
  use the last fitting one. Oversized arguments use ordinary browser
  wrapping. Keep the active wrap icon white on solid blue (light #0056d6,
  dark #1261cc), inactive gray/transparent, and preserve clipboard text.
- Preserve labels, links, original historical sources, author credit, data
  provenance and accessibility. Use figure-md or glue:figure, concise self-contained
  captions; dynamic media include descriptive labels and posters.
- Reproducible Matplotlib: cm mathtext, base font size 12, reusable relative
  size variables, lw=2 and ms>=8 where appropriate, legible bold spines and
  globally controlled ticks, light grid, no overlapping labels. Function calls and
  assignments stay on one physical line where feasible.
- Use responsive static-first JS, native keyboard controls, clear units, accessible
  reset, purposeful controls, light/dark design. Pair figures and related
  interactives in a tab-set if aligned; leave unmatched activities separate.
- New Manim: accurate dynamical storytelling, committed source script and asset
  provenance, responsive MP4 and poster; render separately from book deployment.
- Once the author explicitly accepts a figure, protect its executable code, assets,
  stored output, caption/presentation settings and layout against unrelated updates.
  Record accepted source/output checksums. Seek figure-specific authorization before
  changing accepted figures. Existing graphics are preservation candidates, not
  assumed to have explicit new acceptance.
- Keep the source layout and URLs stable. CI builds once from the checked-out
  commit and deploys _build/html only after checks pass. Development PRs never
  publish. Use Jupyter Book 1 until a planned migration. No independent tag or
  GitHub Release for minor updates; chapter milestones only with author approval.
- Combine routine checks with implementation releases. Use VERSION and
  Design/CHANGELOG.md for each version, the active chapter's
  Design/CHAPTERNN_DEVELOPMENT_MAP.md (NN = two-digit chapter number) for
  planned work; retain acceptance and failure evidence without needless increments.
  Ask permission before initiating agentic handoff.

- Each implementation release uses the same descriptive title in the changelog heading and GitHub-ready release summary: `## vX.Y.ZZ — Short Descriptive Title` (including any subrelease suffix). Below the heading, include a concise, GitHub-ready one-sentence release summary in the changelog, a description of changes, integrated verification and outstanding gates, and an exact GitHub development commit (or changed-files ZIP when connector writes are unavailable). Milestones retain full-source recovery archives. Provide a next-release prompt; routine successful checks do not receive independent versions.

## Rendered JavaScript Integrity

Rendered pages must not contain duplicate initialization scripts or conflicting global declarations. Prefer correcting registrations before serialization. If unused upstream scripts persist despite supported configuration, narrowly allowlisted post-build removal may be used before strict rendered validation, preserving unrelated bytes and recording removals. Unknown patterns must fail closed. Preserve notebook launch functionality and retain uncaught browser errors as deployment blockers. Require zero Thebe bootstrap, loader and kernel configuration scripts across active pages.

## Colab-first notebook execution

The rendered book must be readable without a live Python kernel. Students execute and modify notebooks in Google Colab via the rocket menu; retain source downloads and browser-native JavaScript activities. Disable Thebe and Binder unless an explicit instructional need warrants reconsideration. Preserve Rendered JavaScript Integrity and uncaught browser error gates.

## Reproducible Instructional Animations

Retain executable scene source, input assets and provenance, environment and render instructions, published video and poster. Keep animation development in `Manim/`, excluded from the normal JupyterBook build; render offline. Record numerical model assumptions and distinguish illustrative motion from measured or predictive trajectories. Verify scene-to-media correspondence by rendering and visual comparison before claiming reproducibility. Protect accepted source, inputs, video and poster with fingerprints; require scene-specific author authorization before changes. A preservation baseline is not author acceptance.

### Hybrid scientific artwork and self-contained Manim scene cells

Preserve realistic background artwork, composition and instructional sequence; correct quantitative axes, spectra, trajectories and vectors through reproducible Matplotlib or Manim overlays. Regenerate backgrounds only with explicit author authorization. Retain original artwork, overlay source and accepted media fingerprints. Each scene correction must remain a complete single writefile cell in the chapter Manim notebook without unnecessary external solver dependencies. Preserve original notebook provenance separately and require scene-specific authorization for published media replacement.

## Visualization-First Responsive Interactive Design

Use at least 75% of available embedded width for scientific displays and at most 20% for right-hand controls (target 78/2/20). Use the zoom-stable narrow-container and phone reflow rules below rather than a premature fixed 760-pixel breakpoint. Use unpadded label-value grids, accessible segmented choices, meaningful observable feedback, keyboard operation and responsive iframe heights. Verify scientific invariants and reset; avoid redundant instructions and decorative whitespace. Preserve accepted artwork and scientific models.

### Zoom-stable interactive layouts
Preserve the 78/2/20 display/gutter/control arrangement on desktop and tablet through 120% normal page zoom wherever the embedded width remains usable. Phone-sized screens retain stacked controls. Wrap controls within their column; do not hide overflow. Use a 480 CSS pixel emergency reflow threshold and a 600 CSS pixel device-width heuristic, not a claimed exact zoom detector. Test viewport contraction at 80–200% and verify real browser zoom on hosted pages. Fit same-origin iframe height to content on resize, tab activation and disclosure changes.

### Responsive containment and independent diagnostics

Constrain nested controls and labels within their allocated columns, retain accessible touch targets, and use compact native disclosures for optional preset collections. Measure iframe height from natural document flow, not a viewport-dependent minimum height. Validate both document and container overflow; never conceal overflow as a substitute for correcting it. Run each device/zoom/activity case independently and retain geometry and screenshots for failures.

## Scientific display alignment and complementary panels
Center right-hand controls against the active scientific graph or diagram, excluding headers, readouts, captions and assumptions. Derive alignment from live geometry; preserve stacked phone layouts and 78/2/20 width allocation. Separate detailed complementary panels into full-width tabs when simultaneous comparison is unnecessary; retain one native numbered figure, caption, attribution and cross-reference. Preserve original artwork and scientific data.

### Independent scientific display layout and scoped alignment
Keep the scientific display in its natural, intrinsic-height left column. A tall or expanded control panel must never create shared grid tracks that stretch the graph row, introduce blank space between its heading and display, or move the display down. Center the compact right-hand panel on the actual active canvas or diagram using CSS where possible or an isolated control-only offset when needed; never move the display to align it. Scope geometry selectors to the same active layout, explicitly require both visible, and test against inactive or hidden sibling panels. Never use a document-wide generic aside selector. Compact wide controls may use accessible native disclosures for secondary options. If an author expands a panel too tall to center without overlapping the toolbar, keep it reachable from the start of its own column, without shifting the scientific display; restore exact alignment when it fits. Keep the three-pixel compact-state center tolerance, 78/2/20 allocation, phone reflow and independent toolbar wrapping. Preserve graph/calculation models. Verify direct initial state as well as manual mode selection; retain actual graph and control rects, owner section, center delta, heading gap, clipping, HTML, screenshots and traces on browser failure.


### Intrinsic-ratio fitting for complementary figure tabs
Fit each image within the available panel width and the figure height limit while preserving its original aspect ratio. For tabbed panels use an opt-in intrinsic-size rule (auto width and height, max-width: 100%, max-height: 60vh, centered); do not override one dimension to 100% while constraining the other. Keep original pixel assets, calibrated plots, native figure number, shared caption and attribution intact. Verify intrinsic versus rendered dimensions, centering and containment across desktop, tablet and phone.

## Self-contained visual assets (author approved v1.3.06.01)

Prefer original reproducible local artwork over remote figure URLs. Use quantitative vector artwork and hybrid physical context where useful. Keep generation source, attribution and license records. Preserve historically significant photographs as licensed local copies where possible. Never label synthetic or theoretical data as historical measurements; obtain author approval for schematic substitutes. External links serve attribution and supplementary reading, not essential figure delivery.


## New figure typography (v1.3.06.02.01)

Use 16 pt base, mathematical and axis labels, 14 pt tick labels, 2.5 pt trajectory strokes, open vector arrows of 2–2.5 pt, and subordinate construction strokes of 1–1.25 pt. Check actual content-width legibility and label collisions; do not retroactively change accepted assets without figure-specific authorization.

## Compact desktop contents navigation

At the theme desktop breakpoint (1200 CSS px), target a 240 px secondary contents sidebar, .85 rem links, 1.35 line height, 12 px horizontal padding and compact nesting. Use the shared theme width variable to recover article width. Preserve primary navigation, native mobile drawers, theme colors, focus/active states and accepted interactive proportions. Do not alter accepted visual assets to compensate for global layout. Require rendered responsive regression and author review.

## Shared reading-time metadata (v1.3.06.04.01)

- Reuse the accepted IntroPhysics two-column banner, icons, accessible region, responsive container stacking and light/dark palette across instructional chapters. Render immediately after the title, not in home or Preamble.
- Estimate visible conceptual reading at 150 words/minute and worked-example study at 120 words/minute; round upward to the next five minutes, preserving zero. Parsed MyST prose is authoritative; source inventory is an independent preflight. Count visible example wrappers once, including ModernPhysics etamu-exercise admonitions and legacy exercise directives. Exclude removed cells, assignments, checkpoints, explicit reference reading, code/output, math and optional media; count ordinary instructional captions.
- Maintain explicit chapter-specific revision dates in chapter-revision-dates.json. Never replace a content revision date with an archive timestamp, build date or book-wide interface change. Omit unknown dates until authoritative evidence is provided. Title-only chapters have zero minutes and examples.
- Gate publication on exact chapter scope, matching example counts, reproducible parsed audit, correct one-per-chapter markup and responsive accessibility. Keep notebook execution, Colab and all preservation gates independent.

## Efficient horizontal annotation placement

Prefer side-by-side explanatory text when it increases usable graphical area without reducing readability. Match canvas dimensions for related tabs where practical; verify intrinsic fit at desktop and narrow viewports, preserve scientific geometry and typography, and require figure-specific author approval before modifying accepted artwork.

## Figure reproducibility environments

Accepted artwork and historical test sources retain exact SHA-256 protection. Mandatory deployment tests verify scientific geometry and deterministic fresh-process generation within the current environment; never compare renderer-dependent bytes across environments as a proxy for scientific correctness. Historical exact replay uses a separate pinned environment and fails on any byte mismatch. Record dependency versions, platform, backend and filename diagnostics. Never regenerate published assets as a side effect of validation.

## Security-aware reproducibility — v1.3.06.08.04
Security updates supersede historical pins. Record old versions for provenance only; never require installation of known vulnerable dependencies. Preserve accepted SHA-256 fingerprints and run portable scientific and deterministic tests in maintained environments. Audit resolved build, figure and Manim dependencies before milestone publication; review legacy Conda manifests separately and resolve findings before author milestone approval. No accepted artwork regenerated. Patched runtime and online advisory audit pending (local network unavailable).

## Candidate Lifecycle and Deployment Eligibility

Proposed or unaccepted candidates use separate development validation; rejected candidates must not be mandatory runtime deployment gates or published assets. Accepted integrated content retains all scientific, integrity, rendered and browser gates. Superseded or rejected historical fingerprints remain evidence, not a requirement to execute rejected models. Explicit author disposition controls eligibility; record removals and archive exact bytes outside active source. Never remove accepted-content gates to resolve candidate failures. The v1.3.07.04.06 lifecycle checker enforces the recorded Franck–Hertz rejection.

## Shared validation and safe caching

Use one explicit stage manifest for reusable source, scientific and rendered preflight. Every mandatory command must pass; timings and logs are diagnostic, never a substitute for validation. Cache downloads only, keyed by dependency inputs, platform and browser version; always install/check dependencies and verify the exact source. Preserve browser aggregation and candidate lifecycle checks.

### Parallel browser validation
Schedule the complete mandatory browser inventory using two workers by default, with a one-worker fallback preserving manifest order. Historical timings determine priority, not eligibility. Each invocation has independent subprocess, temporary and diagnostic directories; servers bind ephemeral ports and the rendered book is shared read-only. Preserve all cases and tolerances, aggregate failures and timeouts, and report results in manifest order with wall time, cumulative time and worker utilization. Publication requires complete successful accounting. Scientific parallelization and Chapter 3 sharding require separate acceptance.


### GitHub-connected development

Pin production and development commit SHAs and verify the base tree and active protection rules before writes. Use one atomic multi-file commit on the authorized development branch, inspect the exact diff before a non-forced expected-SHA reference update, and retain draft PR validation. Never merge, deploy, change settings or publish a release without explicit author authorization. Retrieve hosted logs and artifacts directly; routine ZIP transfers are optional recovery artifacts. Keep all mandatory validation gates; parallelize only independently audited commands with isolated diagnostics, deterministic accounting and strict failure. Instant only unless the author explicitly authorizes a handoff.


### Focused development validation

Separate manually dispatched focused-development job, read-only permissions, development branches only, no deployment or release. Explicit manifest indices; full source checks, indivisible audited Rutherford group, full scientific prerequisites for rendered/browser work, full rendered prerequisites for browser work. Fresh full build for rendered/browser selection. Focused diagnostics explicitly non-promoting; comprehensive pages workflow and manifests unchanged. GitHub workflow_dispatch requires workflow on default branch before hosted dispatch; local CLI available immediately. No default-branch change authorized.


### Focused execution and isolation

Restricted push validation on `development/focused/**` reads the committed `tools/focused_selection.json` (exact keys scientific/rendered/browser with unique one-based integer manifest indices); manual dispatch remains development-only. PRs to main independently execute focused planner/execution regressions, never the focused job. Read-only contents permissions, no persisted checkout credentials, no production permissions, no promotion check named build. Every run requires full source checks, expands audited Rutherford group, and conservatively requires all scientific/rendered prerequisites for integrated browser work. Exact standalone browser commands use audited scientific dependencies without rendering; unknown commands require full build. Fresh clean/book build for rendered/integrated selection. Unique diagnostics directories outside the checkout, explicit stage/failure status, selection digest and Git commit/tree/clean provenance; hosted validation rejects dirty or mismatched SHA. Plan-only is not a validation pass. Both schedulers and timeout policies, comprehensive workflow/manifests, accepted assets and exact-source protections remain unchanged. Focused success never authorizes promotion. Hosted focused success and deliberate failure must be verified separately before advancing to .12.

For a focused push, edit only the selection manifest on a disposable development/focused/ branch. Do not promote that branch; the comprehensive build on the draft integration pull request is the required gate. Manual dispatch still depends on the workflow existing on the default branch; never modify main to bypass this prerequisite. Local executions may report dirty provenance, but are never promotion eligible.


### Exact-source artifact reuse

Exact-source promotion and same-run artifact reuse: comprehensive build captures clean Git checkout SHA/tree and workflow repository, path, SHA, event, run ID/attempt/ref; on PR this is the tested merge checkout, not necessarily the PR head. Preserve source/scientific/rendered/browser manifests and 80 mandatory commands, scheduler worker/timeout policies, milestone audit and deployment guards. Snapshot complete rendered HTML after rendered verification and require identical bytes after all browser tests. Seal compressed HTML and receipt with per-file size/SHA-256, exact manifest hashes, archive SHA-256 and complete successful scheduler evidence. Upload as a short-lived ordinary artifact, download only by this run/attempt-specific name, verify receipt digest from producer output, source identity, full invocation order/status, browser budgets, inventory and every extracted file into a fresh destination. Reject dirty checkouts, wrong workflows, focused/incomplete evidence, mismatched commit/run/attempt, modified content, duplicates, traversal and links. The required `build` check includes round-trip verification. Only the existing main-only Pages step may use the verified directory; PRs perform the same round-trip but never publish. No cross-run/PR-to-main reuse, cached HTML, or skipped production comprehensive gates. Same-run integrity proof is not independent cryptographic signing or authorization. Prior .11.01 focused workflow remains unchanged. Hosted round-trip and incremental overhead to be verified on draft PR before .13.

A focused, stale, failed, foreign or PR artifact never authorizes a main deployment. A production run must execute fresh comprehensive gates against its own exact checkout and verify the artifact round-trip; any failure blocks publication. A rerun that cannot provide evidence from its own attempt must rerun the complete build.


### Protected asset build isolation

Notebook execution must never overwrite accepted instructional source or artwork. Preserve local notebook CWD for relative data and media. Use a private kernel startup profile to redirect only the audited Matplotlib write to the exact protected Ulrey PNG into external temporary storage; normal figure rendering and glue output remain unchanged. Require the accepted hash before and after the build, actual redirected output, and clean Git status before and after execution; report all dirty paths and fail without restoration or new ignore rules. Retain the isolation report with diagnostics. Both comprehensive and integrated focused builds use the same wrapper; local integrated builds require a clean checkout. This targeted redirect is not a general filesystem sandbox. Do not modify any protected instructional source without explicit author approval. The comprehensive required check and production-only promotion guards remain authoritative.


### Infrastructure acceptance and performance evidence

Record exact development head, tested merge SHA/tree, workflow/run/attempt, diagnostic ZIP and validated HTML receipt hashes, complete gate inventory, timeout policies, worker metrics, clean-source evidence and production isolation. Separate hosted technical acceptance, author visual acceptance and production promotion. Timing comparisons across runner instances or cache states are observational; distinguish wall and cumulative time, successful and partial runs, and never infer a causal speedup or regression from a single pair of runs. Record matched replicated measurements before changing scheduling; no performance goal can weaken scientific or browser coverage, accepted-source integrity, exact-source provenance or required comprehensive gates. Focused checks remain non-promoting. The accepted .12.01 infrastructure and .13 assessment are recorded in CHAPTER04_INFRASTRUCTURE_ACCEPTANCE_v1.3.07.04.13.md; future changes must receive their own full comprehensive validation.

### Accepted standalone Manim animation protection

For an approved standalone instructional animation, register SHA-256 of the exact rendering notebook, extracted executable scene, MP4 and poster. Keep the rendering notebook outside book execution; use the accepted media unchanged. Unnumbered Watch activities use responsive native video controls, no autoplay, inline playback, poster, accessible physical description, visible direct link and a text equivalent with attribution. Preserve the accepted explanatory context and presentation; distinguish illustrative cutoffs and animation time from physical predictions. Verify source, copied media, rendered location and responsive browser playback within the existing comprehensive gates. Any alteration to accepted assets or presentation requires explicit author approval.

## Dependency-driven regression validation

Browser regression coverage shall follow affected instructional components and transitive dependencies, including at milestones. Retained certifications require verified source, rendered presentation, runtime environment and test fingerprints; missing, stale or unknown evidence requires recertification. Keep the existing comprehensive gate until the certification mechanism and safety tests are accepted. Static contracts do not establish computed geometry, keyboard behavior, zoom or theme correctness.

## Risk-based validation policy (v1.3.07.06.08)

Author-approved replacement of mandatory comprehensive development validation and the experimental certification lifecycle. Suspend certification issuance, rebuild comparison and shadow fingerprint collection; retain historical evidence and tools. Routine audited non-presentation paths run source and scientific checks without browser or build. Audited interactive paths select up to three affected browser suites; unknown, deleted, shared, notebook or mixed broader changes fall back to comprehensive validation. Compare the actual push-before SHA to HEAD, not a permanently accumulating baseline; invalid base falls back to comprehensive. Manual comprehensive dispatch retains all 80 invocations. Production pages workflow and exact-source artifact contract remain unchanged pending the next release's production policy and smoke-test acceptance. No historical certification is used. Static notebook edits are not yet distinguished from presentation edits; this conservative limitation is intentional.

## v1.3.07.06.09 — Applicable browser validation

Workflow 52773679517 passed on 43f6ee80e4f93027aa9441fa11bbba8bcad9f659 in 366 seconds. Routine plain markdown paragraph edits (strict conservative character and cell structure comparison) build and run rendered checks without browser on focused development. Production retains all source/science/rendered checks, exact-source snapshot and same-run artifact verification; audited routine changes run existing shared code-wrap, contents and reading browser suites, affected interactive changes add their suites, unknown changes and manual dispatch run all 20. Existing smoke suites reused rather than introducing a new fixture. Production evidence derives the same applicable browser inventory from the actual event base. No certification processing. Benchmark pending: next routine metadata push should skip build/browser; compare against 366-second comprehensive baseline. This policy supersedes previous mandatory comprehensive browser requirement. Hosted tests pending.

### v1.3.07.07.02 — Same-repository preview safeguards (inactive prototype)

Use /ModernPhysics/preview/ and a generated-only pages-snapshots branch (production/, preview/, publication.json) after explicit activation. Offline assembly verifies independently anchored manifests, preserves exact production and preview bytes, rejects collisions, missing or tampered inputs and unsafe paths. Shared publication concurrency group: modernphysics-pages-publication; future trusted default-branch publisher must hold this lock across snapshot selection, assembly, deployment and successful snapshot recording. No privileged development execution, external token, release creation or deployment. Focused workflow runs eight offline safety tests. Production deploy job reserves the same concurrency group on this development branch only. No snapshot branch created, no publisher enabled. Activation still requires exact current production bootstrap, durable snapshot write/recovery protocol, trusted artifact retrieval and provenance, cumulative preview selection, preview-only metadata and URL checks, default-branch infrastructure authorization and hosted acceptance. Preserve all existing validation gates and protected assets; no certification development. Reduced production artifact acceptance remains outstanding; push-before is not a substitute for last successful publication base.


### Preview publication transaction isolation

A development candidate and a successful focused run never authorize production promotion. Verify exact suite identities, authenticated run/artifact source and digest, and cumulative changes since the last independently committed preview; without a verified anchor require the comprehensive inventory. Retain pending combined generated bytes before publication; atomic compare-and-swap prevents stale journal replacement. Only independently observed deployment identity and outcome can commit or fail the pending transaction; ambiguous outcomes block further publication. Failed/pending snapshots are not accepted baselines. Verify hidden generated files and the complete candidate byte inventory after artifact transport; same-run verification is packaging evidence only, not trusted deployment authorization. No remote journal writes, deployment or activation from focused development.

### Authenticated evidence and durable transaction intent

Before submission, a trusted publisher must persist an immutable canonical intent tied to the exact pending journal head, production and transaction anchors, trusted workflow/source, run attempt and exact artifact ID/digest. Retain its digest independently of candidate data. After a real submission, retain a separately immutable receipt binding that intent to both generic GitHub deployment and native Pages identities. A missing receipt, stale head, untrusted publisher, mismatched artifact, incomplete/conflicting history, or unknown native result blocks reconciliation; never resubmit or infer failure/success from absence. Authenticate GET requests only against explicitly allowed GitHub endpoints; never follow redirects with credentials or accept caller-supplied outcome records as authoritative. Rehearsal proposals and permanent bootstrap records are not historical deployment evidence. The v1.3.07.07.10 local store and mocked evidence reader are inactive prerequisites; cross-run durable storage, actual API contract validation, trusted locking and independently authorized finalization remain necessary before live publication.


## Author-approved deferred validation optimization

Run applicable executable regression tests before subrelease issuance where execution is available. Select tests by complete dependencies; reuse browser evidence only with exact matching rendered inputs, assets, tool/browser versions and test configuration. Fail closed on uncertainty. Preserve all 80 comprehensive milestone invocations and protected assets/publication safeguards. Benchmark equivalent workloads; require explicit author approval before changing deployment gates. Implementation deferred to v1.4.00 repository hygiene and infrastructure reconciliation.


## Local pre-push validation (v1.3.09.07)

Author-approved standard local procedure: identify actual staged changes against independently fetched accepted development base, review plan, independently recompute against committed tree, execute applicable checks before push. Use incremental JupyterBook cache only under existing successful local cache contract; unknown/shared changes fail closed to comprehensive selection, manifest drift blocks pending re-audit. Browser evidence reuse suspended. Connector-only execution limitations must be disclosed; no invented local evidence. Local results are nonpublishing and do not replace comprehensive hosted preview, trusted publisher or all 80 milestone invocations and strict security scanning. See LOCAL_DEVELOPMENT_VALIDATION_v1.3.09.07.md. This supersedes earlier deferred local optimization policy only; no hosted gate changes.
