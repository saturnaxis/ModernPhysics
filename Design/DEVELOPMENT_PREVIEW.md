# Development preview

Start from development. Before committing, stage the complete edit and run the following from the repository root with build and browser dependencies installed.

```bash
git fetch origin development
base=$(git rev-parse origin/development)
work=$(mktemp -d)
python tools/prepush_validation.py plan --base "$base" --plan "$work/plan.json"
```

Review the changed paths, chapters and commands. Commit the staged tree, then run the following in the same shell. If the remote moves, synchronize and plan again.

```bash
git fetch origin development &&
test "$base" = "$(git rev-parse origin/development)" &&
python tools/prepush_validation.py execute --base "$base" --plan "$work/plan.json" --output "$work/report" &&
git push origin HEAD:development
```

A matching successful local cache enables incremental chapter builds. Unmapped dependencies select the complete inventory.

## Pinned build tools

constraints-build.txt fixes every Python package version in the hosted build. Workflow actions are pinned to commit SHAs, with the release noted beside each. Nothing updates these automatically: change them in a PR and let the build validate them. Install the same versions locally with:

```bash
python -m pip install -r requirements-build.txt -r requirements-browser.txt -c constraints-build.txt -c constraints-security.txt
```

The preview omits Google Analytics, so only the published book is counted.

## Hosted validation from v1.4.03

The read-only pages.yml workflow runs the preview job only on development pushes. It compares the tested tree with the retained preview source, including changes from prior failed or unapproved runs. Chapter-local changes run all 12 source, 35 scientific and 13 rendered commands plus the dependency planner's browser selection. All other changes use the complete 80-command path. Manifest identity failures stop the build.

The development cache is keyed by exact source commit. The runner checks file hashes, the previous Git tree, checkout path and Python environment before using Sphinx incremental mode. A missing or stale cache requires a clean build. No browser results are reused. The trusted publisher reads Git objects without executing development code and recomputes scoped coverage against the protected snapshot. A stale source, wrong command or incomplete stage blocks publication.

PR validation and explicit chapter milestone requests use the separate comprehensive build job. Only an authorized manual milestone dispatch on main can replace production. The publisher retains environment review, journal checks and live file verification for both paths.

Check [the preview](https://saturnaxis.github.io/ModernPhysics/preview/home.html) for the tested version and commit. Confirm terminal retention and compare every production fingerprint to the preceding snapshot.
