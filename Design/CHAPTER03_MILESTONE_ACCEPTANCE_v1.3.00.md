# Chapter 3 milestone acceptance — v1.3.00

## Decision

On 2026-12-27 (author local date), the author explicitly approved all seven final Chapter 3 visual acceptance criteria and authorized consolidation into v1.3.00 using Instant only. This closes v1.2.06.05 as an acceptance review of the hosted v1.2.06.04.06 candidate; there was no separate v1.2.06.05 deployment.

All approved criteria:
1. Blackbody controls align against the spectrum without unnecessary whitespace.
2. Compton Apparatus and Data images retain intrinsic proportions.
3. Four interactives display correctly on desktop, tablet and phone.
4. Controls, reset buttons and theme options function as intended.
5. Figures, animations, captions and cross-references display correctly.
6. Worked-example dropdowns and assignment formatting display correctly.
7. Google Colab launch and notebook downloads function correctly.

Earlier explicit approvals of the three corrected static figures and final bremsstrahlung poster/authorized video replacement remain valid. Protect the original Manim provenance and published media. No independent Manim rerender or real browser-zoom certification is claimed beyond the hosted viewport-contraction tests and author approval.

## Hosted candidate evidence

- GitHub Actions [run 141153919899](https://github.com/saturnaxis/ModernPhysics/actions/runs/141153919899), checkout and deployed commit `5e0f44592547f0086d6e0b7cc745a60e48640bc3`.
- `logs_141153919899.zip` SHA-256: `0d88f2baf4116f091c98cefb80984a89a6339b5796beb2a71dc199acf70a7a70`.
- `book-validation(7).zip` SHA-256: `5045d4e1c4e390ef341d761940b9ef2b577c877c9a93fb013580039114f9e8a9`.
- 96 direct viewport-contraction cases (4 interactives × 3 devices × 8 zoom levels), 24 independent manual Sandbox activations, 120 distinct PASS cases, no missing/extra cases and zero failures. Existing rendered tab checks for all four activities at all three viewport classes also passed, including the Figure 3.18 aspect-ratio, fit and centering assertions.
- Source and rendered reports: 17 active pages each, zero errors. Thebe cleanup: 20 generated pages scanned, 19 changed, 74 allowlisted scripts removed, zero errors. Colab notebook launch/download and no Binder/Thebe initializations verified by the strict rendered gate.
- Original 47 visual/source fingerprints, all four scientific models, static figure models, four-level bremsstrahlung convergence, active scene source, release notes, JS and Thebe cleanup unit tests passed. Pages reported success; milestone job correctly skipped GitHub Release creation for a development version.
- The build contained kernel transport warnings on hosted notebook execution and non-blocking telemetry POST responses; no failed deployment gate. Diagnostic artifacts contain captured home and Chapter 3 HTML, source/rendered reports and cleanup report.

## Preservation and consolidation

Reconstruct from the supplied source snapshot 09b81068b6cfe47a035bce1bfeec5693413bc425 plus the complete prior changed-files chain through v1.2.06.02 and the accepted v1.2.06.04.06 cumulative patch. Include all surviving earlier regression scripts, fixtures, histories and Manim requirements/extraction tools. The superseded Thebe extension is not included. The four approved interactive HTML sources are added to the existing 47-entry preservation registry without altering any earlier digest. The 51-entry baseline uses the existing mandatory verifier. The accepted notebook and shared presentation/configuration hashes below are recorded as milestone evidence rather than a new global freeze over shared code.

| Accepted candidate file | SHA-256 |
|---|---|
| `Chapter_3/experimental-quantum-physics.ipynb` | `2ee345b407f811cb1c7490361255f4dfb00cf5e77c81fd012e86483cf316508d` |
| `_static/custom.css` | `64ee6f1608a41fac16fd734a5e30c2dc69883154eb309443db6cb986592a6840` |
| `_ext/responsive_video.py` | `6ee9101ff56095eb7f3bb2a5fb0f28bccf4e219bb4d97108e4c923a8a6c91e65` |
| `_config.yml` | `baba4edb43611bdfa2b1fbb8d789b053c2ff0bbcbb33492b53908e02fef13b68` |
| `_toc.yml` | `9818d098dcf49296d4e1530a7c558306f5e9ca7dde00beabd798a2c37e2e8237` |
| `.github/workflows/pages.yml` | `107fbe1cf44a5335f13cab57f6e94654901109a62b06920cb3371252025c197e` |
| `tools/test_interactive_browser.py` | `ef24bbdf8c57ed163ba45649b6cb24413229ce4eef9cadbcc53045e0caa75e0f` |
| `tools/test_interactives.js` | `c7ddab552aea4b5e54137f603f665be7bde615e9c78983a309ba4f08562c70f5` |
| `tools/test_blackbody_layout.js` | `2219432fcbf7cec1f156e112affbde749f0fc8537f81e33f1522bb56fb5128b1` |
| `tools/clean_rendered_thebe.py` | `ec13cb66f07dc4be02bf8f47dd940b624889605e1e198fae6e10c1e31d54448f` |
| `tools/test_clean_rendered_thebe.py` | `bf47de06905500099f27ffcc119f306eac71440b7e4838f28a82ba3ff6ca04a0` |
| `Design/DESIGN_PRINCIPLES.md` | `f90d26d963bf2122f1c83455dcf32719a0c85bbc64fc2fb3882119784d2d5388` |
 
All other chapters and Preamble notebooks are identical to the original supplied snapshot. The 11 worked examples and two assignment cells retain the accepted v1.2.03.01 content; the instructional notebook has 51 cells, 22 code cells and zero stored errors. All 11 MP4/poster pairs are present. This milestone does not alter any instructional cell, asset, simulation, shared presentation setting, recorded design principle, or CI workflow.

## Archive application

The cumulative changed-files ZIP is relative to the original supplied GitHub snapshot (the v1.2.00 development baseline); extract at repository root. The full-source ZIP contains the complete reconstructed milestone, omitting generated `docs/`, duplicate `Chapter_3/raw.githubusercontent.com/` cache and disposable caches, as specified in the existing deployment guide and milestone workflow. Neither archive contains the obsolete `_ext/rendered_js_integrity.py`; delete that file separately if an intermediate patch left it in an existing checkout. ZIP extraction cannot delete tracked files. Generated docs and duplicate CSV cache cleanup is optional/separate for an existing checkout; the original local CSV and all authored source remain in the archive. No cleanup command, commit, deployment, tag or GitHub Release was initiated in this review.

## Local verification

See the integrated milestone validation results below. A fresh hosted workflow remains required for the exact v1.3.00 commit; the earlier all-green run certifies the accepted candidate, not a new milestone deployment. Local Chromium and JupyterBook are unavailable, so no independent new browser or book execution is claimed.

| Local milestone check | Result |
|---|---|
| Active source validator | PASS — 17 pages, zero errors |
| Existing preservation validator with expanded registry | PASS — all 51 entries, including the original 47 unchanged |
| Release notes, rendered JS and cleanup unit suites | PASS — 7, 2 and 4 tests respectively |
| JavaScript activity models and blackbody scoped layout mock | PASS |
| Static figure numerical checks | PASS |
| Bremsstrahlung four-level convergence and active single-cell source | PASS |
| Python browser test syntax | PASS |
| Candidate archive comparison | PASS — only VERSION, changelog, roadmap and registry changed among the 40 accepted cumulative entries; new acceptance record added |
| Other chapter/Preamble source comparisons | PASS — all 62 source files byte-identical to the original snapshot |
| 11 worked examples and assignment cells | PASS — equal to v1.2.03.01 |
| Current milestone hosted build and browser matrix | NOT RUN — no deployment initiated; prior hosted candidate passed |

