# Reading metadata — ModernPhysics v1.3.06.04.01

## Shared source and policy

Ported from IntroPhysics v1.3.00 source: _ext/etamu_reading_metadata.py, isolated banner rules in _static/custom.css, tools/test_reading_metadata.py, tools/check_reading_validation.py, and tools/test_reading_validation.py. Donor rates, ceiling, word tokenization, parsed-prose classification, HTML/accessible region, book/pencil icons and CSS palette/layout are reused. The dedicated stylesheet is scoped to the banner. No notebook is edited.

Adapt publication to the ModernPhysics TOC (Chapter_1–Chapter_12), recognize visible etamu-exercise admonitions as well as old exercise directives, exclude remove-cell legacy duplicates, replace the metadata paragraph only in Chapters 1–3, and insert after the title in Chapters 4–12. Both empty chapter placeholders are shown honestly at zero. The source scanner is independent and diagnostic; the parsed tree controls publication. Titles, math, code/output, assignments, checkpoints, explicit references and dedicated optional media are excluded; instructional captions count.

## Reproducible inventory

Observed parsed estimates from the local execution-off HTML build. Source-versus-parsed word deltas are in reading-classification-audit.json; separate representations differ in roles, HTML, inline markup and parsed captions. Source/parsed example counts match exactly; execution-enabled outputs may affect final caption totals, so the hosted report controls publication.

| Chapter | Conceptual words | Before class | Examples | Example words | Study | Last revised |
|---|---:|---:|---:|---:|---:|---|
| 1 | 4548 | 35 min | 0 | 0 | 0 min | Unknown |
| 2 | 8745 | 60 min | 8 | 2732 | 25 min | Unknown |
| 3 | 8020 | 55 min | 11 | 3603 | 35 min | 2026-12-27 |
| 4 | 5340 | 40 min | 7 | 1367 | 15 min | 2026-12-28 |
| 5 | 5629 | 40 min | 9 | 1051 | 10 min | Unknown |
| 6 | 4437 | 30 min | 10 | 1401 | 15 min | Unknown |
| 7 | 4567 | 35 min | 8 | 596 | 5 min | Unknown |
| 8 | 6389 | 45 min | 8 | 937 | 10 min | Unknown |
| 9 | 0 | 0 min | 0 | 0 | 0 min | Unknown |
| 10 | 6865 | 50 min | 1 | 115 | 5 min | Unknown |
| 11 | 11869 | 80 min | 6 | 216 | 5 min | Unknown |
| 12 | 0 | 0 min | 0 | 0 | 0 min | Unknown |

Chapter 3 date: 2026-12-27 author milestone acceptance (CHAPTER03_MILESTONE_ACCEPTANCE_v1.3.00.md). Chapter 4 date: 2026-12-28 documented Chapter 4 revisions and approved Rutherford integration (see Chapter 4 development and baseline records). Other dates were not verifiable in supplied source; omit rather than fabricate dates. Banner-only revisions do not change dates. Title-only Chapters 9 and 12 have no prose or examples.

## Verification procedure

Run python tools/test_reading_metadata.py, python tools/test_reading_validation.py, the unchanged strict jupyter-book build . --all, then python tools/check_reading_validation.py and python tools/test_reading_browser.py --html _build/html alongside all existing gates. Pages workflow retains _build/reading-parsed-audit.json with individual parsed reasons and text counts. The exact validator requires 12 entries and exact single fragments, matched example baselines, valid evidence sums and absence from home/Preamble. Browser tests exercise actual rendered chapter pages at 1440/820/375 px in light/dark and verify position, stacking, contrast, counts, date semantics, and no tab stops.

## Local verification limitations

All 30 new source/publication unit tests passed, and the exact publication validator passed after a temporary execution-off build. Forced notebook execution failed locally at kernel startup (socket operation not permitted), not in the reading extension. The parse-only build completed with 13 glue/reference warnings caused by unexecuted cells. Existing rendered check reported five missing glued video entries for the same reason; execution remains mandatory. Chromium executable absent and Playwright download blocked; browser tests not run locally. Hosted verification is required.

## v1.3.06.05.02 F05 integration

Recomputed parsed audit from temporary execution-off build: Chapter 4 caption adds 21 conceptual words (5325 to 5346 parsed, 5324 to 5345 source); 40 minutes before class, seven examples, 15 minutes study and 2026-12-28 revision date unchanged. All other chapter comparisons, estimates and dates identical; all 12 exact rendered banners validated. Algorithm and markup unchanged.

## v1.3.06.06.01 F06 integration

Recomputed parsed audit after complementary Bohr figure integration. Chapter 4 conceptual count decreases by six words (5346 to 5340 parsed, 5345 to 5339 source); 40 minutes before class, seven examples, 15 minutes study and 2026-12-28 revision date unchanged. All other chapter comparisons, estimates and dates match exactly; all 12 rendered banners validated. Algorithm and markup unchanged.
