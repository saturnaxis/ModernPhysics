# v1.3.09.05 — Pre-Push Dependency-Aware Validation (nondeploying)

Parent `36ab05c2c323b917ed6a6184ac353191410ba977`. Reconstructed index exactly matched accepted tree `d50fa6a1a74eeb009bc5c4f90b58e8b0bfde30aa`. Both manifests and existing workflows are byte-identical: preflight blob `180a9ee6c04d1b527acfd3596962bb22ada401f1`, browser blob `22709e407bf0252fe005c4050bd8371036d4f5b0`. All 80 milestone invocations remain mandatory. Evidence reuse development is suspended; no prior receipt is needed to exclude an unaffected development check.

## Local entry point

Stage intended edits. Independently obtain the accepted remote development SHA (do not accept an arbitrary plan-supplied base). Run:

`python tools/prepush_validation.py plan --base ACCEPTED_SHA --plan /external/plan.json`

Inspect and commit exactly the staged changes, then:

`python tools/prepush_validation.py verify --base ACCEPTED_SHA --plan /external/plan.json`

`python tools/prepush_validation.py execute --base ACCEPTED_SHA --plan /external/plan.json --output /external/diagnostics`

The plan uses the complete index tree compared with the accepted base (including already committed local changes); unstaged/untracked or hidden index-flag changes are rejected. Verification independently recomputes the plan from the actual committed tree and requires byte-identical canonical plan, clean checkout and ancestry. Output remains external and publication-ineligible. No workflow calls the entry point and hosted execution is explicitly rejected until approved.

## Selection policy

The existing focused planner resolves source/scientific/rendered commands and its existing exact figure maps are retained; the new entry point extends selection with a chapter notebook inventory, prior exact interactive dependency maps and scoped browser arguments. No scientific, source or applicable rendered gate is removed. Development-only options in code-wrap and reading browser suites restrict their chapter visits; default invocations still perform original full tests.

- Ordinary paragraph-only notebook changes: selected chapter reading browser only (1 invocation).
- Other recognized chapter-local notebook changes without changed structural/dependency signature: Chapter 3 (4 invocations; 1, 2, 3, 20), Chapter 4 (18 invocations; 2, 4–20), other chapters (1 invocation, 20). Code wrap and reading receive explicit affected chapter arguments; Chapter 4 invokes no Chapter 3-specific suite or Chapter 3 page visit.
- Exact Rutherford / detector / Moseley edits: 4 / 3 / 3 invocations, respectively. Accepted figure dependencies retain existing mappings. Chapter 3 interactive HTML changes select the Chapter 3 comprehensive interactive suite.
- Exact excluded release metadata: no browser/build; all source/science checks remain.
- Unknown path, shared assets/configuration, additions/deletions/renames/mode changes, changed notebook headings/targets/imports/recognized cross-chapter references or malformed notebook: all 80 gates. Changed manifest identity or invalid base rejects the plan; use the existing comprehensive path after independent manifest/base reconciliation. The notebook structural signature is deliberately conservative, not a proof of arbitrary Python or dynamic reference closure.

## Incremental build

The local executor retains the existing isolated build for cold/global cases, including clean and --all, and runs the normal incremental `jupyter-book build .` only when a locally generated successful cache marker matches the exact accepted base/tree, checkout location and Python/package runtime identity, with required HTML and Sphinx environment present. Changed paths are touched to ensure incremental invalidation. Existing protected PNG redirect is used on warm builds, hashes checked before/after, and redirected output validated if generated (required when the Chapter 3 notebook changes). The established Thebe cleanup and rendered checks remain. The marker is invalidated on failures and renewed only on successful validation. Local cache is trusted development state, not authenticated evidence or a publication input; neither deployment nor automatic cache import is implemented.

## Verification

139 offline tests passed: all 108 previously accepted tests and 31 new pre-push tests, including actual Git index/commit recomputation, stale/tampered plan, dirty/hidden inputs, exact manifest identity, deletion/rename/mode/global fallbacks, pure prose and chapter-specific scope, mixed changes, warm/cold command routing, failure invalidation and verified execution-stage selection. In a disposable Git worktree reconstructed from the actual accepted tree, Rutherford, Moseley and shared CSS edits selected 4, 3 and 20 browser invocations respectively; actual Chapter 4 and 5 notebook edits produced 18 and 1 and were independently recomputed from their committed trees. The attempted pure-prose real Chapter 4 fixture had no eligible plain-markdown cell; the pure-prose case passed in the synthetic notebook test instead.

JupyterBook and Chromium are unavailable locally; warm/cold build command routing and execution-stage orchestration used mocks, not full live builds. The browser scope options were parsed successfully, but actual browser checks were not executed. Hosted compatibility, cache invalidation behavior, dependency audit breadth and measured wall-time savings remain for v1.3.09.06 acceptance, before any activation. Security scanner, open Pillow advisory, protected instructional assets and publication safeguards remain unchanged.
