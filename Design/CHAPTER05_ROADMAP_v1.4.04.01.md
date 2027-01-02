# Chapter 5 roadmap and validation schedule (v1.4.04.01)

No instructional edits in this scheduling release.

| Stage | Scope |
|---|---|
| v1.4.05 | Useful spelling, grammar and typographical corrections only. Leave science and exposition unchanged; flag scientific ambiguities separately. |
| v1.4.06 | Native Watch admonitions, appropriate checkpoints, selected existing homework (1, 4, 7 proposed) moved to in-class assignments after approval. |
| v1.4.07 | Original static schematics; retain authentic experimental images, attributions and useful captions. |
| v1.4.08 | Candidate GIFs and Manim: Bragg, Bohr, superposition, wave packets, dispersion, double slit/detection, box; tab-sets where useful. |
| v1.4.09 | Candidate JS activities: Bragg, superposition, wave packets/uncertainty, double slit/detection, box; accepted responsive, accessibility and physics standards. |
| v1.4.10 | Final Chapter 5 instructional, media, reading and responsive acceptance. |
| v1.5.00 | Chapter milestone: full 80 invocations, all offline regressions, strict security audits and separately authorized production publication. |

## Operating procedure

1. Before push, use the existing local dependency planner. For audited Chapter 5-only subreleases (e.g. v1.4.05.01), the automatic development preview omits scientific and browser suites, but retains 12 source and 13 rendered checks, offline safeguards, isolated build, artifact round trip and trusted verification. Its header identifies pending regression acceptance. It cannot promote.
2. Restore caches only from the prior retained preview source, and independently verify cumulative scope against trusted main. Unknown/shared/structural changes retain the established comprehensive fallback. New media paths need audited dependency mappings before lightweight eligibility, so later organization/media changes may need a cold comprehensive build.
3. After author approval of a major stage, dispatch **Build and Validate** on development with regression_acceptance=true, publish=false, milestone_version equal to VERSION, and acceptance_source equal to the approved full commit SHA. Failure on mismatched SHA/version; no publication candidate or deploy. Cumulative regression planning uses main, not the last unaccepted preview; it conservatively rechecks earlier Chapter 5 changes until consolidation. Full fallback for uncertain scope. Retain exact-source diagnostics and record author approval.
4. Main retains the existing complete production checks, strict audits and explicit tag authorization. The separate trusted publisher's ID, name association, protected environments and event filters are unchanged.

## Hosted timing acceptance (pending)

Measure warm versus cold preview job duration, source/build/rendered stage timings, and push-to-terminal-snapshot elapsed time; compare with existing scoped/full regression runs. Target 2–3 minutes for warm preview build, not guaranteed deployment latency. Verify exact source, pending banner, unchanged production fingerprints and retention. Dispatch nonpublishing regression acceptance for the exact approved stage.
