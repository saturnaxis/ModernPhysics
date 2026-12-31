# v1.3.09.02 — Security and milestone audit reconciliation

Authoritative main ddbeb4d4cfd94ef96cde8ef64a16009278c571a6; development baseline 383ff6f3cfeb557f72c5cbad9012f061deafd46d.

Main already has printf -- and three strict pip-audit calls. Development retains legacy workflow. No workflow edits authorized. Standalone offline fixture tools/test_milestone_audit_contract.py copies exact authoritative shell body, redirects only temporary output path, mocks Python commands, checks milestone/nonmilestone and failure propagation at each of four calls. Run python tools/test_milestone_audit_contract.py in an isolated environment; execution pending. This is not a vulnerability scan or proof of current hosted workflow behavior. Reconcile fixture against authoritative workflow on future changes.

Prior GHSA-rr9w-vmjp-9cg9 / CVE-2026-137940 evidence in SECURITY_EXPOSURE_v1.3.06.09.md remains historical. Connector rejects Dependabot endpoint and advisory retrieval failed. Obtain current open/closed alert screenshots and patched version evidence; no closure or suppression. Figure pin Pillow 13.0.0, build constraint >=13.0.0, Manim unbounded. Manim README installation does not apply security constraint; propose correction after resolved environment review. Strict actual audit remains required.

Retirement proposals only: environment.yml (Binder), render-environment.yml (Python 3.8), package-list.txt (2021 Conda export). README and _config.yml confirm Colab and disabled Binder; inspected development preview/focused and main milestone build paths use maintained pip manifests. Manim README uses Manim requirements. Full historical/reference dependency scan remains prerequisite to retirement; preserve original exports in history. No deletions.

All 80 comprehensive commands unchanged. No production or publication changes. Security acceptance remains pending current alerts, resolved dependency scans and executable fixture evidence.
