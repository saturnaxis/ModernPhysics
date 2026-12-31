# v1.3.07.07.19.08 — Authorized installation and preview acceptance

## Review candidate (not installed, no live authorization)

This is the final infrastructure release boundary, not another preparation
subrelease. The review candidate preserves the previously accepted executable
adapters and all sixteen infrastructure gates (A14 is closed). The remaining
work after candidate acceptance is administrative installation and acceptance
of the exact live operation, not additional remote rehearsals.

### Read-only installation acceptance

- PR #15 installs the trusted workflows and runtime on main. The existing
  disabled `pages.yml` must stay disabled. In this candidate it is converted
  to a manually dispatched, read-only milestone build, never a direct Pages
  deploy. A separate `comprehensive-pr.yml` supplies the required GitHub
  Actions `build` status check for PRs to main; it runs all original 80
  invocations (12 source, 35 scientific, 13 rendered, 20 browser). No
  publishing permissions or persistent checkout credentials.
- Accept the exact PR #15 head, base, full regression results and required
  build check before authorizing merge. Main must still be the expected base,
  old production disabled, journal and all nine rehearsal references unchanged.
  If the new build check does not register under the required GitHub Actions
  app, stop. Do not bypass the ruleset or re-enable the legacy push workflow.
- Accept and separately authorize integration of PR #16 into the development
  branch, then obtain one comprehensive candidate from the exact resulting
  development head. Do not reuse a historical rehearsal artifact for publication.

### Administrative settings (verify independently before live dispatch)

In repository Settings → Environments verify `modernphysics-activation` and
`github-pages` exist, are restricted to main, have required reviewer
`saturnaxis` (numeric ID 4674360), and disallow administrative bypass.
If this is a single-administrator repository, self-review must be permitted
for that exact account because runtime requires the same administrator to
dispatch and approve. If the required protection features or authenticated
approval API are unavailable, stop. The connected read-only inspection cannot
certify these administrative environment settings; no ruleset or environment
change has been performed. Keep the existing protected references and their
no-rewrite/no-delete rules intact. Do not set broad token permissions or add
a personal token as a workaround.

In Settings → Secrets and variables → Actions → Variables leave
`MODERNPHYSICS_AUTHORIZATION` absent until the author separately approves
one exact operation and installed main SHA. No new workflow needs a blanket
enable switch. Newly installed workflows have only a manual dispatch trigger;
privileged jobs require the exact repository variable value:

```
<operation>:<installed-main-40-hex>:<canonical-approval-sha256>
```

Set it only for that specific transaction, dispatch only from main with the
exact same operation, JSON and digest, and approve the protected environment
only after comparing those identities. Clear the variable after the run
terminates or the result is ambiguous. Never rerun a privileged job. The
Python CLI separately verifies the canonical JSON, workflow identity, repository
ID, main head, first attempt, checkout, administrator actor and actual
environment approval before enabling process-local execution. Imports remain
disabled. The variable is not a substitute for the authenticated approval.

### Exact disposition (separate author authorization required)

The journal must still be at
`2be75fcf6f0c4a3a91407bb802152fc42fe76b7e`. Recover the already approved
preparation artifact **18345151105** (run 53000859113), not a regenerated
transaction. The original archive digest is
`a3d97a708eec6c61153d880fc429c12b63329e61a7fdc74f2b0074ea6872ec30`.
Use `operation=disposition` and the exact `APPROVAL` mapping defined in
`tools/live_executor.py`:

```json
{"artifact":18345151105,"parent":"2be75fcf6f0c4a3a91407bb802152fc42fe76b7e","child":"6c9338af7418d390f048571250e0ae8d40d851a7","tag":"b594cc607daf8dcc2b6dfc8efc6a11590e9e54a2","bundle_sha256":"4b99d5efc59bf41a2236772cbdca9ce9e8ec9debaeae91fa5c907247a7139a90","custody_anchor_sha256":"148d6c24051f10b2e7aa90d8a610fd55b73e2f4623763ec603d79ac33f425cf1","retention_sha256":"8f63e674be3e9d3936766cda8b8fb2c49f6aa2ed9fc0e43bf6b1b6ff20d44365","evidence_sha256":"e688e620cbe2bb978bb866043d41505e70cd0f7780ca17de6a0e31ea23b922e1"}
```

Canonical digest: derive using the repository canonical serializer; the
read-only regression prints `DISPOSITION_APPROVAL_SHA256`. Authorize the
variable for the actual installed main, not a review commit. Verify the
refreshed evidence, retained intention, single atomic leased branch/tag write,
independent fresh-client readback, and durable outcome anchors. If rejected or
ambiguous, preserve observations and stop; any recovery uses a **separate**
`recover-disposition` approval with independently acquired anchors, never a
second disposition submission.

### Preview and milestone acceptance

After verified disposition, independently bind the exact comprehensive
development artifact (run, attempt, source, artifact ID and digest) and
the retained disposition outcome. Require a separate `publish` approval
against the expected journal head. For routine preview, milestone must be
null. Stage combined bytes, verify original production and preview inventory,
verify the fresh environment deployment association before appending pending
state, retain intent and independently read back, recheck association before
the single native Pages submission, retain receipt, and independently verify
authenticated terminal outcome. Reconcile with a new separately approved
`reconcile` dispatch; never replay the POST. An ambiguous initial native
response or missing durable receipt remains blocked pending independently
authenticated evidence. Do not manufacture receipt identities.

Production updates only at an explicitly approved chapter milestone. When
needed, after verifying the installed replacement for `pages.yml` is
read-only, the administrator may enable that milestone candidate build
workflow for the approved manual build; it cannot deploy. The exact successful
milestone artifact must be explicitly included in a new publication approval.
The same pending journal and reconciliation safeguards apply. No main-push
publication and no independent deployment path.

The release is closed only after successful hosted acceptance, separately
authorized installation, verified disposition, successful first exact
preview publication and terminal journal readback. Do not expand the
infrastructure plan beyond that boundary. Resume Chapter 4 instructional work.
