# Deployment and cleanup

## Current workflow (v1.3.01)

The author-accepted v1.3.00 source milestone is the starting baseline. Chapter 4
development begins with v1.3.01; see [the roadmap](CHAPTER04_DEVELOPMENT_MAP.md)
and [baseline validation](BASELINE_VALIDATION.md). The v1.3.00 acceptance record
identifies the hosted candidate run and author approval; it does not claim a
new hosted run on the exact milestone commit.

1. Use GitHub Pages Settings → Build and deployment → Source: GitHub Actions.
   The existing .github/workflows/pages.yml uses the repository GITHUB_TOKEN
   and scoped permissions. No custom deployment token is required. Apply an
   incremental changed-files archive at the repository root (including hidden
   files when provided), after checking VERSION and backing up the base.
2. A pull request to main builds and validates only. An authorized push to
   main or manual main workflow dispatch builds and can deploy automatically
   if all gates pass. Do not push/dispatch simply to test without authorization.
   The workflow uses Ubuntu 24.04, Python 3.11 and requirements-build.txt;
   it executes notebooks from their source directories, rejects notebook
   errors and uploads only _build/html. No routine local build is required;
   optionally use `jupyter-book build . --all` with pinned dependencies locally.
   Manim renders are separate; the normal book build uses published media.
3. Student Python execution is Google Colab through the rocket menu, with
   downloadable notebook sources. Binder and Thebe are disabled. Browser-native
   JS activities work without a kernel. Do not re-enable the obsolete Binder
   environment or Thebe extension to troubleshoot. The strict post-build
   cleanup removes recognized residual upstream Thebe scripts, records removals
   and rejects unknown patterns. Rendered validation then checks zero obsolete
   scripts, duplicate declarations, Colab/download links and local media.
4. Preserve mandatory source, fingerprint, release notes, physics, numerical,
   active scene, JS integrity and desktop/tablet/phone Playwright gates.
   Inspect build.log, source-check.json, rendered-check.json, thebe-cleanup.json,
   browser-diagnostics/ and captured HTML in the book-validation artifact.
   Do not treat a stale HTML check or local source run as hosted acceptance.
   Inspect active pages, media, cross-references, scientific displays, tabs,
   and student launch/downloads; obtain author acceptance before milestones.

## What may be removed

The full-source v1.3.00 milestone already omits generated docs and the duplicate
CSV cache. v1.3.01 requires no deletions. If older clones still contain these
directories, check whether they are tracked and unique authored assets are
preserved before separately authorized cleanup.

| Path | Decision |
|---|---|
| docs/ (historically ~99 MiB, 476 files) | Generated legacy Pages output. Absent from accepted full-source milestone. If present in an older clone, remove only after verified Actions deployment and author approval. Preserve any unique authored artifacts; the legacy docs/_static/double_slit.html was an alternate while _static/double_slit_jupyterbook.html is active. |
| Chapter_3/raw.githubusercontent.com/ | Obsolete URL cache; absent from milestone. Historical duplicate of Chapter_3/oil_drop.csv (SHA256 5a1380f4e4476176dd50b74ac22d82b9a5bd30d74d8c4b00910bd78e35886545); local-first loader/fallback already implemented. |
| _build/, **/.ipynb_checkpoints/, **/__pycache__/ | Disposable generated local caches; not source. |
| Local Manim media/ render caches | Optional cleanup only after preserving accepted videos/posters, scene sources and assets. Keep Manim/ itself. |
| Preamble/*-old.ipynb | Excluded and not active in TOC. Archive only with author permission; not a deployment prerequisite. |
| conf.py | Legacy generated Sphinx config; _config.yml is authoritative for Jupyter Book. Retain unless direct Sphinx use is ruled out and deletion approved. |
| render-environment.yml, package-list.txt | Historical Python 3.8/2021 exports, not current CI dependencies; retain pending separately approved archival/deletion. |
| environment.yml | Historical/local notebook dependency reference, not an active Binder service or CI environment. Keep in this release. |
| _static/, _ext/, Chapter_1/–Chapter_12/, Preamble/, Manim/, Design/, tools/ | KEEP source, historical references, authored assets, regression gates and provenance. Also keep logos, favicon, config/TOC, LICENSE.md, home.md and README.md. |

Do not run indiscriminate git clean, rewrite history or remove source assets
merely because a local build has copied them. For older clones, the previously
planned tracked-generated-output cleanup used git rm only on docs/ and
Chapter_3/raw.githubusercontent.com/ after deployment verification; no removal
command is necessary for this milestone source.

## Release behavior

Update VERSION and prepend the identically titled CHANGELOG section with a
short GitHub-ready summary per development release. Development versions
(including v1.3.01) do not create official GitHub Releases. A successful
authorized main build deploys whether developmental or milestone. After
explicit author acceptance, chapter milestones v1.3.00 through v1.12.00 are
eligible under the existing workflow to create a tag and exact-commit source
ZIP (excluding generated docs and duplicate cache) **after** successful deploy.
The workflow creates an official release titled ModernPhysics vX.Y.00 and uses
the exact changelog section for notes. It refuses to retarget an existing tag.
If the release job alone fails, rerun it on the same commit; do not move the
tag or increment merely to repeat a successful check. Never rewrite an
accepted milestone. v1.4.00 is the next planned milestone, not yet authorized.

## Historical migration reference

Initial source snapshot: 09b81068b6cfe47a035bce1bfeec5693413bc425.
The initial migration from tracked docs to Actions was documented in v1.2.01,
with the older validation record retained in BASELINE_VALIDATION.md. The
accepted Chapter 3 hosted candidate already deployed through Actions.
Reference: PHYS 2425 workflow
https://github.com/saturnaxis/IntroPhysics/blob/main/.github/workflows/pages.yml
(observed main, workflow commit 578d555ecf9ed5f439a2c23a7bbb5461512101e2,
requirements-build.txt commit 430233faaa190be04229c92722c1cdd39c56c3c6).
ModernPhysics adapts that workflow to its own TOC, extensions and media.
