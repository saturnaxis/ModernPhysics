# Deployment and cleanup

For current operations use [Development preview](DEVELOPMENT_PREVIEW.md), [Milestone publication](MILESTONE_PUBLICATION.md) and [Branch cleanup](REPOSITORY_CLEANUP_v1.4.04.md). The instructions below document earlier versions. A push to main does not publish the book.

## Historical workflow (v1.3.01)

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


## Exact-source validated HTML artifact (.12)

Exact-source promotion and same-run artifact reuse: comprehensive build captures clean Git checkout SHA/tree and workflow repository, path, SHA, event, run ID/attempt/ref; on PR this is the tested merge checkout, not necessarily the PR head. Preserve source/scientific/rendered/browser manifests and 80 mandatory commands, scheduler worker/timeout policies, milestone audit and deployment guards. Snapshot complete rendered HTML after rendered verification and require identical bytes after all browser tests. Seal compressed HTML and receipt with per-file size/SHA-256, exact manifest hashes, archive SHA-256 and complete successful scheduler evidence. Upload as a short-lived ordinary artifact, download only by this run/attempt-specific name, verify receipt digest from producer output, source identity, full invocation order/status, browser budgets, inventory and every extracted file into a fresh destination. Reject dirty checkouts, wrong workflows, focused/incomplete evidence, mismatched commit/run/attempt, modified content, duplicates, traversal and links. The required `build` check includes round-trip verification. Only the existing main-only Pages step may use the verified directory; PRs perform the same round-trip but never publish. No cross-run/PR-to-main reuse, cached HTML, or skipped production comprehensive gates. Same-run integrity proof is not independent cryptographic signing or authorization. Prior .11.01 focused workflow remains unchanged. Hosted round-trip and incremental overhead to be verified on draft PR before .13.

Inspect the ordinary validated-html-RUN-ID-ATTEMPT artifact receipt.json and html.zip alongside book-validation logs. For production, only the verified HTML directory is uploaded to the separate Pages artifact; neither the receipt nor diagnostics are published. Do not manually reuse a previous run artifact or dispatch main for testing.


### Protected asset build isolation

Notebook execution must never overwrite accepted instructional source or artwork. Preserve local notebook CWD for relative data and media. Use a private kernel startup profile to redirect only the audited Matplotlib write to the exact protected Ulrey PNG into external temporary storage; normal figure rendering and glue output remain unchanged. Require the accepted hash before and after the build, actual redirected output, and clean Git status before and after execution; report all dirty paths and fail without restoration or new ignore rules. Retain the isolation report with diagnostics. Both comprehensive and integrated focused builds use the same wrapper; local integrated builds require a clean checkout. This targeted redirect is not a general filesystem sandbox. Do not modify any protected instructional source without explicit author approval. The comprehensive required check and production-only promotion guards remain authoritative.


### Infrastructure acceptance (.13)

The accepted .12.01 development PR run 52662495602 passed all 80 mandatory invocations and the same-run validated HTML round-trip; both artifacts 18204621902 and 18203888459 were independently checked. See CHAPTER04_INFRASTRUCTURE_ACCEPTANCE_v1.3.07.04.13.md for receipt provenance, counts, isolation report and performance comparison. This closes the infrastructure workstream, not the production promotion gate. Any subsequent commit, even documentation-only, requires fresh comprehensive validation. Prior artifact receipts are historical evidence only; keep main untouched and draft PR unmerged until explicit authorization.
