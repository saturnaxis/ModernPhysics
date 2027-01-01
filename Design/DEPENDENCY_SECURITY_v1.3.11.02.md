# v1.3.11.02 dependency security reconciliation

Author accepted technical run 53074859743, artifact 18376066546, commit f6b326e07f9b6390e5d76f6b18423cfe07d0cb2c: 151 offline tests, 80 comprehensive invocations, six reading tests and protected Ulrey isolation passed. Security remains blocked.

Installed audit reported docutils 0.21.2 CVE-2026-144963 and CVE-2026-144966 (fix 0.23.1), setuptools 79.0.1 GHSA-xmj3-9gf7-h52w (fix 84.1.0), Pillow 13.0.0 CVE-2026-137940 (no fix reported). Figure audit reproduced Pillow. Manim audit failed resolving pangocairo. GitHub advisory lookup returned 404; current full Dependabot inventory unavailable.

Install pkg-config, libcairo2-dev and libpango1.0-dev on isolated runner before Manim audit, verify pangocairo >=1.30.0. Preserve independent strict scans, no ignores. Probe each proposed patched version independently against complete maintained build/browser requirements using pip dry-run with fresh resolution; retain reports/logs. Probe Pillow available versions, which alone cannot establish advisory clearance. No package pin changes until compatibility evidence; resolver success is necessary but not sufficient, subsequent exact-source full regression required. In particular legacy Jupyter Book 1 / MyST constraints may conflict with docutils 0.23.1. No migration authorized. No production or development changes. All technical gates remain. This is a diagnostic correction, not security acceptance.

## v1.3.11.02.01 setuptools correction

The author accepted technical and diagnostic evidence for 3df843210d0dcd841589813e8db77577667e00b7, run 53075794804, artifact 18374739258. All 151 offline tests and 80 comprehensive invocations including six reading checks passed with protected asset isolation. The Manim prerequisite check found pangocairo 1.52.1.

The resolver accepted setuptools 84.1.0 for PYSEC-2026-3447 and GHSA-xmj3-9gf7-h52w. Require it directly and verify the imported version, module path and interpreter before tests and after scanner installation. Retain both logs and require pip check. Hosted verification remains pending.

Security remains blocked. myst-parser 3.0.1 requires docutils >=0.18,<0.22, excluding 0.23.1 for CVE-2026-144963 and CVE-2026-144966. The index listed Pillow 13.0.0 as latest and all three audits reported CVE-2026-137940 without a fix. Keep strict scans and compatibility probes active with no exceptions.
