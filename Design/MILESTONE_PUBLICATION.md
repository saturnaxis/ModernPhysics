# Production publication for ModernPhysics v1.4.00

Use the existing read-only milestone build and protected publisher. No publication follows a push, release creation, PR, or validation-only dispatch. Routine development previews keep their own trigger.

After review and merge, enable the existing pages.yml workflow. Keep the github-pages environment restricted to main with the administrator as required reviewer. Set MODERNPHYSICS_AUTHORIZATION to milestone:<full installed main commit>:1.4.00 only for the approved publication window. Do not overwrite another pending authorization.

Run ModernPhysics milestone candidate (read-only) on main with milestone_version 1.4.00. Leave publish unchecked for validation alone. Checking publish requests deployment after a successful build. Review the run, audit reports, candidate digest and exact tag before approving the downstream github-pages environment. No manual approval JSON is needed for this path.

The build uses the immutable v1.4.00 source c906dee3d24b062a57b8c0bbb6d1b25d389b49e1. Only PR #21 and the exact release validation have temporary exceptions for docutils 0.21.2 CVE-2026-144963 and CVE-2026-144966 and Pillow 13.0.0 CVE-2026-137940. These remain unresolved. Retain strict unfiltered results. All other PR and milestone scans retain strict failure behavior.

The publisher requires the verified snapshot 8b62cce48cecd895fe8315b16b7094c373b94b3b and its 327 retained preview files. Changed refs, unauthorized callers, unresolved transactions and ambiguous candidates block submission. Use a fresh dispatch, never rerun a failed submission. Clear the authorization after use. If a pending journal exists, inspect recovery evidence before any further publication. Confirm OFFICIAL_PUBLICATION_RETAINED and live fingerprints before declaring success. No deployment is performed by the isolated assembly rehearsal.
