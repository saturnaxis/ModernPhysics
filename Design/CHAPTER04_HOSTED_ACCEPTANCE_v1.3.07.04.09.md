# v1.3.07.04.09 hosted technical acceptance

Documentation-only GitHub integration pilot. VERSION remains 1.3.07.04.09. No instructional, workflow, fingerprint or validation changes authorized.

## Exact-source evidence

- Accepted commit: `af6841227f96de57984c25511c2f72a4aa67c3b1`.
- Connector-resolved push run: [52646799323](https://github.com/saturnaxis/ModernPhysics/actions/runs/52646799323), workflow number 60; build job 162921967352; validation artifact 18198240869.
- Prior read-only hosted review recorded successful production deployment, 12 source, 35 scientific, 13 rendered and 20 browser invocations (80/80), and Chapter 3 responsive coverage of 96 standard plus 24 supplemental cases (120/120).
- Both pip and Chromium exact-key caches restored; OS dependencies and consistency checks retained.

## Recorded performance

| Metric | Seconds |
|---|---:|
| Browser wall time | 162.95 |
| Cumulative browser execution | 324.81 |
| Worker 1 | 162.95 |
| Worker 2 | 161.86 |
| Chapter 3 browser suite | 134.21 |
| Scientific command total | 59.98 |
| Four Rutherford scientific viewport tests | 34.81 |
| Previous sequential browser baseline (.08.01) | 336.87 |
| Earlier sequential browser baseline (.07) | 249.23 |

Recorded average worker utilization: 99.65%; effective concurrency approximately 1.99x. Cross-run timing comparisons include runner variability. Scientific parallelization is recommended for the next approved release; Chapter 3 sharding is deferred for evaluation, not a change to mandatory coverage.

## Historical identifiers

The previous accepted baseline (.08.01), commit `da8ad7481da92dac333131f39d122b4e38a02e8c`, recorded historical run 142373943299; connector lookup by commit returned 52644424416. The discrepancy remains unexplained; retain both identifiers and do not overwrite historical records. Commit SHA is the source identity; run and artifact identifiers identify validation executions.

## Pilot boundaries

Author confirmed the Production Branch Protection ruleset saved and active, with default branch targeting, no bypass, required PR and GitHub Actions build check, up-to-date branch requirement, deletion and force-push restrictions. Evidence is author confirmation and reviewed screenshots, not independent ruleset API retrieval. Pilot PR must remain draft and unmerged; its own hosted validation is pending. No production deployment or milestone publication is authorized. No fresh manual visual acceptance is asserted.

## Final hosted pilot acceptance

Hosted pilot PR #2, run 52650467008, artifact 18199553222: 80/80 mandatory invocations and 120/120 Chapter 3 responsive cases passed; deploy and milestone skipped. Main af684122 unchanged. Browser wall 189.75 s, cumulative 377.83 s; scientific 84.95 s. Active ruleset 30851657 independently verified via REST: default branch, no bypass, PR and strict build required, deletion and non-fast-forward restrictions.

No fresh manual visual acceptance. Multi-file atomic commit execution is evaluated in v1.3.07.04.10.
