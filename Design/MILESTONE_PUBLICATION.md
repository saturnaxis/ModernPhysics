# Production publishing after v1.4.00

## Verified baseline

The [v1.4.00 build](https://github.com/saturnaxis/ModernPhysics/actions/runs/53155072991) used release commit c906dee3d24b062a57b8c0bbb6d1b25d389b49e1. All 12 source, 35 scientific, 13 rendered and 20 browser commands passed. The [official publisher](https://github.com/saturnaxis/ModernPhysics/actions/runs/53155827323) retained 7f7d96329689e2a9d90667cd58d6def45c803f18 with 654 matching live fingerprints (327 production and 327 unchanged preview files). The three historical docutils/Pillow exceptions expired. This record does not claim remediation.

## Routine use

1. Open a PR to main. The required read-only build runs the regression inventory and full book validation. No publication follows a merge or tag alone. v1.4.01 is an operational subrelease. It must not replace the v1.4.00 site.
2. For a future approved chapter milestone, set VERSION and the matching changelog section. All three unfiltered strict dependency scans must pass on the milestone PR and build. Create the matching lightweight release tag on that exact main commit.
3. As the designated administrator, run **ModernPhysics milestone candidate (read-only)** on main. Enter the version without v. Leave Publish unchecked for validation alone. Check it only to request production publication.
4. Verify the candidate and approve the github-pages environment. The protected publisher authenticates the run, source, release tag, administrator, approval and artifact. It recovers preview provenance from the last verified journal commit and its protected intent tag. It validates the preview bytes, requires a forward production version and rejects a pending journal. Normal publication needs no authorization variable, manual digest or JSON.
5. Confirm OFFICIAL_PUBLICATION_RETAINED, the terminal snapshot and live hashes. Stop if a pending state survives. Separate privileged recovery retains independent authorization. Do not retry a pending deployment.

## Workflow retirement

The active entry points on main are pages.yml (PR and manual build), trusted-preview-publisher.yml (protected publisher and exceptional reconciliation), and preview-fast-track.yml (development only, retained until the preview replacement). The former development and recovery fixtures in Design/archive are inert. Historical scripts remain available for evidence and regression testing. The obsolete bootstrap and one-time recovery workflows cannot be used for new publication. Use commit 314c84e872c6d94f2938b589352c580df3044942 for historical inspection.

A bounded scan of 283 tracked text and source files found no references to the three old dependency exports. Maintained pip requirements and constraints remain authoritative. The PR also checks tracked executable references and rehearses assembly on a local-only journal with a synthetic forward version. It creates no real release.

Removed from the active tree:
- .github/workflows/comprehensive-pr.yml
- .github/workflows/content-recovery.yml
- .github/workflows/focused-development.yml
- .github/workflows/infrastructure-offline-acceptance.yml
- .github/workflows/live-preview-rehearsal.yml
- .github/workflows/milestone-acceptance.yml
- .github/workflows/performance-acceptance.yml
- .github/workflows/publication-recovery-evidence.yml
- .github/workflows/trusted-bootstrap-evidence.yml
- .github/workflows/trusted-live-executor.yml
- .github/workflows/trusted-retention-recovery.yml
- environment.yml
- render-environment.yml
- package-list.txt

## Branch retirement inventory

No remote refs are deleted by this change. The connector cannot delete branch refs. After merge, recheck each candidate against the exact head below, confirm zero commits ahead of main and no new open PR or operational reference. In GitHub → Branches → All, delete only the exact matching unprotected branch. Stop on any mismatch. Do not use bulk deletion or change protection.

- `milestone-acceptance/v1.3.11` — `246959ab52a0387ca0343e1f6fe3cc2c2f0d8f30`
- `review/activation-credential-fix` — `0e2b2b979251a50a3d83717fc7ed0d64519e7153`
- `review/bootstrap-abandonment` — `0406bf65169a2f5d686aea9a46fdaa87a7457e24`
- `review/bootstrap-canonical-pagination` — `5ac660e5c1510bf15025858f4afe2e378a91f14c`
- `review/bootstrap-evidence` — `0473bc1f98d0c6cce45470ca69635b404a101911`
- `review/bootstrap-lifecycle` — `c77805e8ecf2f89487aac477162b79a536ac38d5`
- `review/bootstrap-pagination` — `8736d54889e8436e38a48ab051e3020abbeaf5c0`
- `review/bootstrap-resolution` — `97032a29478210f1640b6e654c627ce756074198`
- `review/bootstrap-waiting` — `9d7465a8ee95cb88bd8ab9accade70ea43d6b253`
- `review/publication-recovery` — `5379f34eddf28d801ea828939e62fb47d971ebb9`
- `review/recovery-input-hotfix` — `796d0242f22ce737c3d0cecb1dcb5d3ffcc271f7`
- `review/retention-credential-hotfix` — `6446426471742d8aee0db4b5a9efefb138842653`
- `review/trusted-retention-installation` — `824095da46c3c4e70731a03ab9fc061a068d8a28`

Keep main, development and pages-snapshots. Preserve the four protected atomic evidence branches, all tags, and the two referenced review branches (bootstrap-operational-safeguards and live-preview-publication). The docutils and performance investigation branches have one and three unique commits respectively. Archive or reconcile them before any retirement. Keep the integration branch while it carries this PR. Repository cleanup is independent of live publication.
