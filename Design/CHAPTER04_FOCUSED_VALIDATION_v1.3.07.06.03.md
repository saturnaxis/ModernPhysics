# v1.3.07.06.03 — Chapter-Specific Development Validation

**Release summary:** Record hosted acceptance of v1.3.07.06.02 (runs 52753772698/52753772700; artifacts 18240914716/18242561610; 80/80 invocations, 24/24 Franck–Hertz cases, exact-source round-trip). Add conservative automatic chapter selection from an explicit ancestor commit on focused branches. Only audited Chapter 4 paths may omit the Chapter 3 activity browser suite; unknown/shared/deleted paths select all suites. Retain all scientific, source and rendered checks and the unchanged comprehensive production gate. Hosted planner and timing acceptance pending.

## Procedure

Use a development/focused/ branch based on the accepted integration head. Set tools/focused_selection.json to an auto_base object containing the full accepted ancestor SHA, or retain explicit manifest selection. Automatic selection compares the entire committed tree delta to that ancestor, not just the last commit. The auto-mode selection file is metadata; its full ancestor SHA is validated and its digest recorded. Explicit mode retains its existing semantics. Unknown paths, deletions, shared CSS/JS, build configuration and validation code require full focused coverage. The initial infrastructure change itself requires full coverage. Focused results never qualify for promotion. After author acceptance, integrate the exact accepted batch into the existing draft PR using a separately authorized fast-forward; comprehensive validation remains mandatory. No main changes or deployment.

## Follow-up

.04 executable presentation contracts; .05 component certification and dependency fingerprints; .06 coverage audit and hosted timing comparison. Do not remove existing comprehensive tests before explicit acceptance. Timing improvement is not yet measured.
