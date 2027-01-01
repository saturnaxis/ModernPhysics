# v1.3.09.07 — Local development validation operating procedure

Author approved local-only adoption following run 53068500035 and closure commit 81408fc8457874b93f1592c45d8a823cf41466da. This is a procedural activation, not a hosted gate change.

## Local checkout procedure

Use the maintained Python/Node build and browser environment: install requirements-build.txt and requirements-browser.txt with constraints-security.txt, run pip check and install Playwright Chromium with dependencies. Use a normal local Git checkout on development, not GitHub Actions. Fetch origin development and verify its full SHA against the independently observed accepted remote head. Do not proceed on divergence or an unexpected head.

Example (POSIX shell, from repository root; use a fresh external diagnostics directory per attempt):

```sh
git fetch origin development
BASE=$(git rev-parse origin/development)
git merge-base --is-ancestor "$BASE" HEAD
# Review and stage only intended changes using git add <paths>.
git diff --cached --stat
OUT=$(mktemp -d)
python tools/prepush_validation.py plan --base "$BASE" --plan "$OUT/plan.json"
# Review plan.json, including changes, reasons, chapters and commands.
git commit -m "Describe the approved development change"
python tools/prepush_validation.py verify --base "$BASE" --plan "$OUT/plan.json"
python tools/prepush_validation.py execute --base "$BASE" --plan "$OUT/plan.json" --output "$OUT/results"
# Only after successful execution and review:
git fetch origin development
test "$(git rev-parse origin/development)" = "$BASE" && git push origin HEAD:development
```

Run each command only after the preceding command succeeds; stop on any failure. For PowerShell use equivalent variables and external temporary paths. If the remote moves, reconcile without force and regenerate the plan and validation. Do not reuse an old plan after any source change. A first run or invalid local cache uses a cold build. Keep successful local build output for subsequent incremental runs; failed checks invalidate cache markers. Never copy local cache into publication evidence. Review results/prepush-report.json and stage diagnostics. Unknown/shared changes select comprehensive validation; manifest drift rejects the plan pending inventory re-audit. Metadata-only and no-change plans follow existing planner behavior. Exact historical Chapter 4 protection remains binding.

## Connector-only development

GitHub API commits do not provide a persistent local checkout or executable warm cache. Do not claim local execution for connector-only edits. Where unavailable, report the limitation and retain the existing comprehensive hosted validation; do not fabricate a pre-push result. Existing automatic preview and trusted publisher remain byte-identical and require their existing evidence. Local results are never publication eligible. No mandatory Git hook or new gate is installed.

## Acceptance and scope

151 offline tests and 80 comprehensive milestone invocations retained unchanged. Hosted benchmark measured 78.24% combined validation savings on Chapters 5/6, not actual deployment savings or Chapter 4 performance. Strict milestone security scanner and all publication safeguards remain mandatory. No browser evidence reuse, new workflow, ruleset change, production promotion or repository cleanup authorized. Next: read-only hygiene/security inventory and explicit retirement approvals, then final comprehensive milestone acceptance. VERSION remains unchanged until milestone reconciliation.
