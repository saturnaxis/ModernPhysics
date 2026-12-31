# v1.3.09.02 — Security and milestone audit reconciliation

Authoritative main ddbeb4d4cfd94ef96cde8ef64a16009278c571a6; development baseline 383ff6f3cfeb557f72c5cbad9012f061deafd46d.

Main already has printf -- and three strict pip-audit calls. Development retains legacy workflow. No workflow edits authorized. Standalone offline fixture tools/test_milestone_audit_contract.py copies exact authoritative shell body, redirects only temporary output path, mocks Python commands, checks milestone/nonmilestone and failure propagation at each of four calls. Run python tools/test_milestone_audit_contract.py in an isolated environment; execution pending. This is not a vulnerability scan or proof of current hosted workflow behavior. Reconcile fixture against authoritative workflow on future changes.

Prior GHSA-rr9w-vmjp-9cg9 / CVE-2026-137940 evidence in SECURITY_EXPOSURE_v1.3.06.09.md remains historical. Connector rejects Dependabot endpoint and advisory retrieval failed. Obtain current open/closed alert screenshots and patched version evidence; no closure or suppression. Figure pin Pillow 13.0.0, build constraint >=13.0.0, Manim unbounded. Manim README installation does not apply security constraint; propose correction after resolved environment review. Strict actual audit remains required.

Retirement proposals only: environment.yml (Binder), render-environment.yml (Python 3.8), package-list.txt (2021 Conda export). README and _config.yml confirm Colab and disabled Binder; inspected development preview/focused and main milestone build paths use maintained pip manifests. Manim README uses Manim requirements. Full historical/reference dependency scan remains prerequisite to retirement; preserve original exports in history. No deletions.

All 80 comprehensive commands unchanged. No production or publication changes. Security acceptance remains pending current alerts, resolved dependency scans and executable fixture evidence.

## Author evidence and executable acceptance

Author supplied two Dependabot advisory screenshots on 2026-12-31. They show Pillow (pip), affected versions <=13.0.0, patched version None, ImageMath signed integer division/modulo overflow (CWE-190), and process crash (SIGFPE). These screenshots establish the displayed advisory, not a complete alert inventory or independently refreshed upstream status. Previous exposure audit identified no direct ImageMath use, untrusted TIFF processing or upload interface; static published pages do not execute the affected Python path. Residual build, figure and Manim dependency risk remains; transitive reachability is not proven absent. Retain open alert, avoid unsupported substitution, monitor upstream patch and audit resolved environments. No suppression, dismissal or scanner exception authorized. Strict milestone gate must fail closed if scanner reports vulnerability.

Offline fixture retrieved from commit 8677be3a913533cdf5bd23f69e8b8a54a18ca2bf, blob adf7bbcafc87d27a4b90c6fbc211aeb22aabdb32. Local reconstructed file independently matched Git blob hash exactly. Executed python fixture -v in isolated local environment: three unittest methods passed, including four failure subtests (six scenarios total), 0.226 s, exit 0. Corrected printf, exact generated manifest and fail-closed propagation verified with mocked Python commands. No actual dependency scan, hosted run or deployment claimed.

Disposition: security reconciliation and offline fixture acceptance complete; vulnerability remediation and full milestone security acceptance remain open. Ready for nondeploying v1.3.09.03 dependency-aware regression selection development, without changing deployment gates. All 80 milestone invocations remain mandatory. Legacy retirement remains conditional on complete reference audit.
