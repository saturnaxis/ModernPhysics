# Colab-first execution audit

Author decision: Colab is the student execution environment; Binder and Thebe are unnecessary. Run 141015843568 failed rendered validation after compilation. The previous page-context extension did not resolve duplication. Disable both launch services in _config.yml and remove the legacy explicit Thebe registration in conf.py. Keep Colab and source downloads. The captured Chapter 3 HTML confirms the exact Colab and _sources URL patterns used by the new checker.

## Required deletion (ZIP extraction cannot delete files)

Delete `_ext/rendered_js_integrity.py` from the repository. Its registration is removed in the patch. No other required deletions.

## Configuration audit

README.md and home.md already direct students to Colab. Retain environment.yml (legacy Binder environment, potentially useful locally), package-list.txt (historical inventory), render-environment.yml (legacy build environment), and conf.py (legacy Sphinx configuration, now without explicit Thebe registration). Active CI uses requirements-build.txt; no dependency changes. Do not edit historical docs output or notebooks. Thebe may remain a transitive installed package, but must not initialize in rendered pages.

## Acceptance

Run source validation, release-note and rendered-policy fixtures, and existing JS physics tests. Hosted clean build must verify zero Thebe initialization, no Binder links, correct Colab links and existing source downloads on all active notebooks; retain existing desktop/mobile browser tests and diagnostics. Local Jupyter Book/Sphinx unavailable; actual rendered output and external Colab launch require hosted/author verification. No deployment performed.

Local results: 17 active pages, zero source errors; six release-note tests and two rendered-policy test methods passed; all existing JavaScript physics checks passed; Python browser and checker compilation passed. Both prior hosted HTML captures rejected for Thebe and Binder; existing Colab and download link patterns recognized using a temporary source-file fixture. Workflow and browser test unchanged.
