# Moseley containment corrective release

Base: v1.3.07.04.03 (original source plus incremental patch). Hosted run 142322093596 passed rendered fallback checks and integrated F09 responsive checks, then failed standalone `Atomic number, Z` containment. Later browser suites were not reached.

Local Chromium 144 reproduced both candidates: at 1100 CSS px, SVG left 12 px, rotated label left approximately 6 px. Central baseline moves label left edge to approximately 14 px, preserving font size and anchor. Both templates and generated candidates receive exactly the same one-attribute change; active HTML equals corrected math candidate. Original candidates, templates, active HTML, prior test scripts, history helper and acceptance registry archived with exact hashes. Original candidate registries remain unchanged and resolve archived bytes. Corrected assets and tests are separately fingerprinted by active registry. Notebook, math paths, physical model and CSS layout unchanged.

## Local verification

- Targeted actual Chromium containment: 32 checks per candidate (four widths, two themes, two viewport contractions, two frequency modes); all 64 passed. Targeted probe reused one page at device scale 1; full tests retain original device-scale settings.
- Full standalone browser suites attempted concurrently: first 12 cases per candidate completed without assertion failure; execution timed out during case 13, so neither full suite nor iframe/math-specific tail is certified locally.
- Original candidate unit tests 5/5; math candidate 3/3; release notes 8/8; fallback regression 1/1; 17 active pages zero errors; detector 23 hashes; Moseley 38 hashes; Rutherford, F05–F11 source preservation checks passed.
- Subsequent browser source audit: Franck–Hertz standalone and combined tests use untransformed SVG getBBox coordinates; current candidate HTML has no rotate transforms, so no identical rotated-baseline issue identified. These tests and later rendered browser suites remain unverified. No gates removed or tolerance increased.
- Hosted build and complete browser sequence required before proceeding. No deployment or consolidation performed.
