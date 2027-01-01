# Production publishing after v1.4.00

## Verified baseline

The [v1.4.00 build](https://github.com/saturnaxis/ModernPhysics/actions/runs/53155072991) used release commit c906dee3d24b062a57b8c0bbb6d1b25d389b49e1. All 12 source, 35 scientific, 13 rendered and 20 browser commands passed. The [official publisher](https://github.com/saturnaxis/ModernPhysics/actions/runs/53155827323) retained 7f7d96329689e2a9d90667cd58d6def45c803f18 with 654 matching live fingerprints (327 production and 327 unchanged preview files). The three historical docutils/Pillow exceptions expired. This record does not claim remediation.

## Routine use

1. Open a PR to main. The required read-only build runs the regression inventory and full book validation. No publication follows a merge or tag alone. Operational subreleases do not replace the v1.4.00 production site.
2. For a future approved chapter milestone, set VERSION and the matching changelog section. All three unfiltered strict dependency scans must pass on the milestone PR and build. Create the matching lightweight release tag on that exact main commit.
3. As the designated administrator, run **ModernPhysics milestone candidate (read-only)** on main. Enter the version without v. Leave Publish unchecked for validation alone. Check it only to request production publication.
4. Verify the candidate and approve the github-pages environment. The protected publisher authenticates the run, source, release tag, administrator, approval and artifact. It recovers preview provenance from the last verified journal commit and its protected intent tag. It validates the preview bytes, requires a forward production version and rejects a pending journal. Normal publication needs no authorization variable, manual digest or JSON.
5. Confirm OFFICIAL_PUBLICATION_RETAINED, the terminal snapshot and live hashes. Stop if a pending state survives. Separate privileged recovery retains independent authorization. Do not retry a pending deployment.

## Workflow retirement

The two active workflows are pages.yml (development push, PR and manual milestone build) and trusted-preview-publisher.yml (protected publication and exceptional reconciliation). The standalone preview-fast-track.yml was retired in v1.4.03. The former development and recovery fixtures in Design/archive are inert. Historical scripts remain available for evidence and regression testing. The obsolete bootstrap and one-time recovery workflows cannot be used for new publication. Use commit 314c84e872c6d94f2938b589352c580df3044942 for historical inspection.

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

See [v1.4.04 cleanup](REPOSITORY_CLEANUP_v1.4.04.md) for the surviving branch heads, investigation archive and protection boundaries. The original v1.4.01 inventory is preserved in Git at 6398553bb89fa65915dc195f366b7665bc037926.
