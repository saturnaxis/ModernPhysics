# Deployment migration and cleanup

## Setup (one time)

1. Back up the current `main` commit, including the existing `docs/` tree. The
   supplied GitHub ZIP identifies the source commit
   `09b81068b6cfe47a035bce1bfeec5693413bc425`. Create a development branch if
   preferred. Extract the changed-files ZIP into the repository root (including
   hidden .github/ and .gitignore). Commit normally, not generated build HTML.
2. In ModernPhysics → Settings → Pages, set Build and deployment → Source to
   **GitHub Actions**. No custom deploy token is required. The workflow uses the
   repository GITHUB_TOKEN with per-job permissions. Ensure the Pages environment
   permits main deployments. Do not delete the current docs yet.
3. Trigger the workflow via a push to main or Actions → Build and deploy
   ModernPhysics → Run workflow (main). A PR to main builds and checks only.
   The workflow uses Ubuntu 24.04, Python 3.11, Jupyter Book 1.0.4 and the
   extension versions used in PHYS 2425, with Modern Physics-specific dependencies.
   It executes notebooks from their source directories, checks failures, uploads
   exactly `_build/html`, and deploys that artifact. Manim is not run by CI.
4. Inspect Actions logs and downloaded book-validation reports. Verify published
   home and Chapter 3 at the existing Pages URLs, all chapters, PDFs, static media,
   tabs, math, figures and launch links. Especially confirm all 11 Chapter 3
   videos and Chapter 1/2 existing media still render. Do not count the old docs
   HTML audit as a successful new build. If the hosted build fails, resolve
   dependencies or notebook issues before removing docs or publishing a milestone.
5. After a successful new deployment and author acceptance, remove tracked
   generated output (commands below) and push. Confirm a second green deployment.
   The repo history remains available for rollback. No local rebuild is necessary
   for normal releases; optionally run `jupyter-book build . --all` locally.

## What may be removed

| Path | Decision |
|---|---|
| `docs/` (~99 MiB, 476 files) | Remove AFTER first verified Actions deployment. It contains copied/generated chapter HTML, figures, notebook downloads, theme files, search index and media. Preserve any unique authored artifact before deletion; e.g. docs/_static/double_slit.html is an old alternate not referenced by active source, while _static/double_slit_jupyterbook.html is active. Generated hashed image files need to regenerate from notebook code/outputs; verify them visually. |
| `Chapter_3/raw.githubusercontent.com/` | Remove after applying the local-first loader; only contains an exact duplicate of `Chapter_3/oil_drop.csv` (SHA256 5a1380f4e4476176dd50b74ac22d82b9a5bd30d74d8c4b00910bd78e35886545). Old NumPy DataSource URL cache; new fallback uses BytesIO instead. |
| `_build/` (not in snapshot) | Disposable local build/cache; already ignored. It is generated on Actions, never commit it. |
| `**/.ipynb_checkpoints/`, `**/__pycache__/` (not in snapshot) | Disposable local directories; ignore, not source. |
| Local Manim `media/` render caches (not in snapshot) | Optional cleanup only after copying accepted video/poster outputs and retaining scene sources. |
| `Preamble/*-old.ipynb` | Excluded by config and not active in TOC; archive separately if desired, not a deployment prerequisite. Do not delete pending author confirmation. |
| `conf.py` | Root file is an old auto-generated Jupyter Book configuration; `_config.yml` is authoritative for `jupyter-book build`. Optionally remove after confirming no direct Sphinx builds rely on it. |
| `render-environment.yml`, `package-list.txt` | Obsolete for this new CI (Python 3.8 / 2021 package export). Can archive or remove after acceptance if no local environment relies on them. |
| `environment.yml` | Keep: Binder/interactive notebook environment. Review later, separate from deployment. |
| `_static/`, `_ext/`, `Chapter_1/`–`Chapter_12/`, `Preamble/` | KEEP. Contains active sources/data/historical references, local Sphinx extension, real assets, videos/posters and JS. Also keep logos, favicon, _toc.yml, _config.yml, LICENSE.md, home.md and README.md. |

After the successful hosted deployment:

```bash
# From the ModernPhysics repository root; verify these are the expected paths.
git rm -r docs
git rm -r Chapter_3/raw.githubusercontent.com
git commit -m "Remove generated Pages output and duplicate CSV cache"
git push
```

If the generated directories are already absent, omit the corresponding command.
A successful cleanup-only check does not need another version increment; if cleanup
is part of a different release, record it in that release's changelog. Never run
git clean indiscriminately. Removing tracked directories does not shrink previous
Git history; history rewriting is unnecessary and is not recommended here.

## Release behavior

VERSION initially 1.2.01 is a proposed development baseline, not a retroactive
claim of verified Chapter 2 acceptance. For each implementation update, advance
VERSION and prepend a matching section to Design/CHANGELOG.md. A successful
main-branch build deploys regardless of minor or milestone status.
Development commits and PR builds create no tags. After explicit acceptance,
set VERSION to 1.3.00 for Chapter 3 (subsequent milestones 1.4.00 to 1.12.00).
After successful deployment, the milestone job creates v1.3.00 and attaches
an exact-commit source archive excluding generated docs and duplicate cache; it
refuses to retarget an existing tag. No retroactive tag for the initial baseline.
Following a milestone, bump VERSION before the next normal development commit;
never rewrite an accepted tag. If only the release job fails, rerun that job on
the same commit rather than advancing or moving its tag.

Reference: PHYS 2425 workflow
https://github.com/saturnaxis/IntroPhysics/blob/main/.github/workflows/pages.yml
(observed main, commit 578d555ecf9ed5f439a2c23a7bbb5461512101e2 for that file);
requirements-build.txt observed at commit 430233faaa190be04229c92722c1cdd39c56c3c6.
ModernPhysics adapts it to a different TOC, extension set and existing media.
