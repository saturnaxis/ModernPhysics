# Chapter 4 comprehensive infrastructure acceptance and performance comparison — v1.3.07.04.13

## Disposition

**Technical infrastructure accepted on the development PR; ready to resume Chapter 4 media candidate development.** This documentation-only release records the accepted v1.3.07.04.12.01 source and completes the infrastructure workstream. It is not author visual acceptance of new media, a production promotion decision, a milestone consolidation, or permission to merge. No instructional source, figures, media, scientific data, manifests, validation tools, workflow, dependency pins or accepted fingerprints are changed. The new documentation commit requires its own fresh comprehensive PR check; prior evidence never substitutes for it.

## Source identity and hosted acceptance

- Repository: saturnaxis/ModernPhysics; development branch `development/github-integration-pilot`; [draft PR #2](https://github.com/saturnaxis/ModernPhysics/pull/2).
- Accepted development head [f9b7c129b59c28af44c1c56ad5dc588f8f8da4c1](https://github.com/saturnaxis/ModernPhysics/commit/f9b7c129b59c28af44c1c56ad5dc588f8f8da4c1), VERSION 1.3.07.04.12.01.
- [Comprehensive workflow 52662495602](https://github.com/saturnaxis/ModernPhysics/actions/runs/52662495602), attempt 1, build job 162974028955: success. PR merge checkout `fa135a6ad3c8dea6ca5a2080a739d717f9c34954` has parents production main `af6841227f96de57984c25511c2f72a4aa67c3b1` and the accepted development head, with matching tree `defb3733d6182fd00ccae7c32d15f0e838d72733`. The receipt records `refs/pull/2/merge`, event pull_request, workflow path .github/workflows/pages.yml, and production_context false. GitHub commit and run metadata independently checked.
- Production main unchanged; Pages configuration/upload, deploy and milestone skipped. Active production ruleset 30851657 rechecked via GitHub: default branch, no bypass, required PR and strict GitHub Actions `build` check; deletion and non-fast-forward restrictions remain.
- [Independent focused planner run 52662495652](https://github.com/saturnaxis/ModernPhysics/actions/runs/52662495652), job 162974028331: 17 tests passed; actual focused-development job skipped on PR.

## Verified evidence

Both artifacts retrieved via GitHub; outer ZIP SHA-256 and CRC independently verified against GitHub metadata. The validated HTML bundle's internal archive and receipt were also independently checked.

| Evidence | Artifact | SHA-256 |
|---|---:|---|
| [Book validation](https://github.com/saturnaxis/ModernPhysics/actions/runs/52662495602/artifacts/18204621902) | 18204621902 | `97ea45bbfc2bab6709556a5e70da65b63093ecbbdab0142944a391791a1ede25` |
| [Validated HTML](https://github.com/saturnaxis/ModernPhysics/actions/runs/52662495602/artifacts/18203888459) | 18203888459 | `41a384106ca7c7ddd5cf3277165aacf036ea32bbdfe63a51fee39e27efe09a58` |
| Receipt (producer digest) | 18203888459 | `316524dc638a4fb9346ff9bf3a9b7cab05eefbb3d5a69b82ef3fbd1f2b2c9778` |
| Inner html.zip | 18203888459 | `9f4458a92beb2c6d23b7b0c441f317ef6df236295575cd98e0b60111de9e45de` |

The receipt and diagnostic summaries/metrics agree exactly; all ordered command identities agree with the checked-in manifests, all exits zero, all expected counts executed. Source manifest SHA-256 `4794728466e91f4069d33953f9d2bb9bb74d7470c5bffa45be699a8883c3605a`; browser manifest SHA-256 `109d240788dc63e57c405ff87484b741c2f1b82cad26da3fe254536477d4609`. Independently verified every inner HTML file name, unique inventory, byte count and SHA-256: **325 files, 90,867,056 bytes**. Same-run hosted capture, snapshot, seal, upload, download and verify all passed; no cross-run or PR-to-main reuse.

| Stage | Passed / expected | Wall s | Cumulative s | Workers |
|---|---:|---:|---:|---:|
| Source | 12/12 | 1.18 | 1.12 | 1 |
| Scientific | 35/35 | 74.62 | 107.21 | 2 |
| Rendered | 13/13 | 2.45 | 2.39 | 1 |
| Browser | 20/20 | 245.56 | 490.43 | 2 |
| Total mandatory | 80/80 | 323.81 (sum of stage walls) | 601.15 | — |

- Chapter 3: 96 responsive + 24 supplemental manual Sandbox cases, 0 failures. Runtime 221.63 s, budget 600 s. Other 19 browser invocations retain 180 s each (longest 39.45 s).
- Rutherford: 4 × 7,171 = 28,684 numerical cases, all passed; audited group wall 37.03 s/cumulative 69.68 s. Scientific scheduler 8 tests; browser scheduler 9 tests; both passed, including timeout/failure diagnostics. Browser worker seconds 244.86/245.57, utilization 99.7%/100%.
- Exact-source artifact contract 14 tests; protected-asset isolation 9 tests including the real notebook kernel; focused planner/execution 17 tests separately. These supplemental tests do not change the 80-command inventory.
- Prior partial .12 run 52659869808 stopped at dirty checkout after 60 source/scientific/rendered passes; no browser or artifact seal. Current actual notebook build produced redirected PNG 210,924 bytes, SHA-256 `8c6c67e1d5551207fb9ccd5dcebc5f54a388eebfe2fba27dbb90e0f541ced0b6`. Accepted Chapter_3/Ulrey1918_Tungsten_Bremsstrahlung.png SHA-256 before and after `9db4be3e641bf43114649c9268cc93a8fa307a5908b9911f1c478601911aa0ed`; checkout clean, report success, build exit 0. The distinct generated digest is expected; never overwrite the accepted asset or restore changes to hide a dirty checkout. Redirect is scoped to the audited write, not a general filesystem sandbox.

## Infrastructure closure

| Workstream | Technical disposition |
|---|---|
| Shared preflight and caches (.08/.08.01) | Complete manifests, strict failures; both pip and Chromium exact-key cache hits in current run; dependencies and OS tooling checked, no cached HTML. |
| Browser aggregation and parallel scheduling (.07/.09) | All 20 suites, two workers, isolated logs/ports, strict aggregation; deterministic manifest order. |
| Scientific parallelization and timeout resilience (.10/.10.01) | Audited four-command group only, independent outputs, two workers, 600/180 s browser budget, process group cleanup and explicit failures. |
| Focused development (.11/.11.01) | Prior non-promoting hosted success 52658182885 (12 source + 1 scientific), invalid selection failure 52658273508 before execution, standalone-browser success 52658582104 (12 + 2 + 1, 16 responsive cases). PR planner tests pass. Full integrated focused wrapper is shared with comprehensive build; no new hosted integrated-focused run is claimed. |
| Exact-source artifact (.12) | Same-run comprehensive source identity and rendered HTML byte integrity proven; fresh production build would still be mandatory. |
| Protected asset isolation (.12.01) | Real notebook kernel and full hosted comprehensive run pass; preserve all protected bytes; explicit dirty-path failures. |

## Performance comparison

Times in seconds. Earlier serial baselines are not controlled benchmarks; the legacy .08.01 serial browser total is 336.87 s in its acceptance record, 336.81 s when summing rounded per-suite entries. Keep historical records rather than silently normalizing them. Use wall time for elapsed stage cost, cumulative time for work performed, and mark unavailable stages rather than treating them as zero.

| Release / context | Run | Scientific wall or serial total | Rutherford group wall | Browser wall or serial total | Browser cumulative | Status |
|---|---:|---:|---:|---:|---:|---|
| .07 prior production serial | 142351543228 | 58.39 | — | 249.23 | — | pass |
| .08.01 prior production serial | 142373943299 | 94.80 | — | 336.87 | 336.81 (rounded sum) | pass |
| .09 production parallel browser | 52646799323 | 59.98 | 34.81 (serial group) | 162.95 | 324.81 | pass |
| .09 PR pilot | 52650467008 | 84.95 | — | 189.75 | 377.83 | pass |
| .10 PR timeout failure | 52652098330 | 72.88 | 37.42 | — | — | 79/80; 49/120 Chapter 3 |
| .10.01 PR | 52653618126 | 60.62 | 28.65 | 199.27 | 397.10 | pass |
| .11 PR | 52655142596 | 50.74 | 20.53 | 166.28 | 331.77 | pass |
| .11.01 PR | 52658150239 | 49.82 | 21.12 | 166.27 | 332.23 | pass |
| .12 PR dirty snapshot | 52659869808 | 61.21 | 28.50 | not run | not run | 60/80 |
| .12.01 PR accepted | 52662495602 | 74.62 | 37.03 | 245.56 | 490.43 | pass |

Historic .08.01 run identifier discrepancy (142373943299 versus connector-resolved 52644424416) is retained in the .09 acceptance record; do not treat them as independent benchmark samples. Baseline sources: CHAPTER04_HOSTED_BASELINE_v1.3.07.04.07.json, CHAPTER04_HOSTED_BASELINE_v1.3.07.04.08.01.json, CHAPTER04_HOSTED_ACCEPTANCE_v1.3.07.04.09.md and .10.01.md, CHANGELOG.md, plus directly inspected artifacts 18201004385, 18203231114, 18203641853, 18204621902.

- Relative to the previous full .11.01 PR baseline: scientific wall +49.8%, group wall +75.3%, browser wall +47.7%, cumulative browser +47.6%. All 20 browser commands and 30/35 scientific commands slower; median per-command ratios 1.406x browser and 1.464x scientific. Chapter 3 142.73 → 221.63 s (+78.90 s). These widespread increases are consistent with a run-level performance difference; causality is not established. No claim that the redirect caused the slowdown (scientific runs before book build, and browser after it).
- Latest browser wall is 27.1% below .08.01 serial total and 1.5% below .07 serial wall, while cumulative browser work is greater; comparison across runners/releases is observational. Current effective browser concurrency 490.43/245.56 ≈ 2.00; scientific group concurrency 69.68/37.03 ≈ 1.88. Near-full utilization indicates scheduler idling is not the principal observed browser issue.
- Both caches hit; actual book build/cleanup and clean snapshot succeeded. Seal start to verification result ~7.72 s (from hosted log timestamps), including upload/download, not an isolated controlled benchmark. This is approximately 1.7% of the ~445 s job-log span, not a reason to remove the integrity check.
- No performance regression is allowed to justify lowering scientific coverage, browser cases, timeout limits, digest checks or source isolation. No optimization implemented here. For future measurements, compare matched exact-source full runs (same workflow/tool versions, runner class and cache state), report replicated wall/cumulative times and per-suite distributions; retain timeout/failure outcomes separately. Investigate repeated slowdowns before changing scheduler logic; Chapter 3 sharding and incremental/cross-run HTML reuse remain deferred, not authorized.

## Readiness and next work

Technical acceptance of the exact .12.01 development tree closes the infrastructure correction series. Resume v1.3.07.05 classical atomic collapse Manim candidate development on explicit request per CHAPTER04_MEDIA_DEVELOPMENT_PLAN_v1.3.07.md and the author's Colab-first scene-source workflow. Preserve accepted instructional artwork, notebooks, outputs, scientific content and assessment material. Candidate development is distinct from integration, author visual approval and publication; reconcile preview/poster requirements with the author's requested render workflow before any integration. Focused checks may be used for development only; full 80-invocation comprehensive validation and exact-source receipt round-trip remain mandatory on the integration PR. No consolidation, deployment, merge, release, main modification, settings change or agentic handoff authorized. The documentation-only .13 commit has its own required hosted check; no claim that this earlier receipt certifies it.
