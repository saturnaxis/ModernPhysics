# v1.3.07.04.10 hosted partial acceptance

Hosted run 52652098330 (artifact 18200367934) partially accepted: 79/80 mandatory invocations, 49/120 Chapter 3 responsive cases, 28,684/28,684 Rutherford numerical cases and 8/8 scientific scheduler tests. Chapter 3 browser suite exited 124 at its 180-second limit; other 19 browser suites passed. Scientific wall 72.88 s, Rutherford group wall 37.42 s, cumulative 70.11 s. Production unchanged; deploy and milestone skipped.

Set an exact-command timeout override of 600 seconds for the comprehensive Chapter 3 browser suite; retain 180 seconds for all others. Record timeout_seconds per suite and timeout budgets in metrics; preserve strict timeout failure, process-group cleanup, two-worker scheduling and all manifests. Add synthetic regression tests for selection, override execution and failure accounting. Hosted acceptance pending.

No fresh visual acceptance. Corrective release remains on draft PR #2; no production promotion authorized.
