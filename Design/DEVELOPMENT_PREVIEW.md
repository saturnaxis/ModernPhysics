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

A matching successful local cache enables incremental chapter builds. Unmapped dependencies select the complete inventory. The development push independently checks the plan against Git and retains it with diagnostics. The plan is advisory on Actions. Only the read-only producer's clean 80-command run and verified candidate round trip can feed the trusted main publisher. Never substitute the local plan for publication evidence.

Check [the preview](https://saturnaxis.github.io/ModernPhysics/preview/home.html) for the tested version and commit. Confirm terminal retention and compare every production fingerprint to the preceding snapshot. The production release stays at v1.4.00.

The two read-only build entry points share a separate privileged publisher. Combining the producers into one workflow requires a coordinated change to the trusted workflow ID, path and event checks on main. Keep those checks intact until that migration is verified.
