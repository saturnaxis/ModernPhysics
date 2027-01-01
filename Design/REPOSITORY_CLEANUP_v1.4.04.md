# Repository cleanup for v1.4.04

The audit started with 14 branches and no open PRs. The accepted v1.4.03 source is `6398553bb89fa65915dc195f366b7665bc037926`. The protected publication journal was at `90577061e26752690062a35d8eb97c6e0ec066f1` with 327 production files from v1.4.00 and 327 preview files. Keep main, development, pages-snapshots, and all tags.

## Seven unprotected candidates

The history-only merge [30780858dedc](https://github.com/saturnaxis/ModernPhysics/commit/30780858dedc19b7d8f06c35d84754c888273b75) retains the exact v1.4.03 tree. Its second parent preserves the isolated docutils probe. Its third parent preserves the complete performance experiment including `186715e6e9d148750cd5246c6c8f1bf7f1c91fe2` and `6ddc3f8572a97a450a1190b03438da20b70d9b8e`. Use a normal merge commit for this PR. Squashing or rebasing could drop those parents.

| Branch | Expected head | Basis for retirement |
|---|---|---|
| `review/activation-credential-fix` | `0e2b2b979251a50a3d83717fc7ed0d64519e7153` | Already merged |
| `review/bootstrap-abandonment` | `0406bf65169a2f5d686aea9a46fdaa87a7457e24` | Already merged |
| `review/bootstrap-canonical-pagination` | `5ac660e5c1510bf15025858f4afe2e378a91f14c` | Already merged |
| `review/bootstrap-operational-safeguards` | `e8b015f1bf154cf869952bbf429d099c348a1401` | Review ref no longer accepted by bootstrap |
| `review/live-preview-publication` | `bd87491bfb0198bc35589f1fd346a1b89ded052c` | Disposition and remote rehearsal entry points closed |
| `milestone-acceptance/docutils-v1.3.11.02.02` | `9610e2abe30c96173fb30dd865e63e5252055cbb` | Investigation archived as second parent |
| `performance-acceptance/v1.3.09.06` | `369da9eba2631f72da99f3fd9a0274f0dd5b4dbc` | Experiment archived as third parent |

After the cleanup PR merges, fetch main and verify the archive and each listed head with `git merge-base --is-ancestor <sha> origin/main`. Require exit status zero. In [GitHub branches](https://github.com/saturnaxis/ModernPhysics/branches/all), confirm each candidate still points to the exact listed commit, is unprotected, and has no open PR or new operational dependency. Delete only matching candidates individually. Skip absent refs and stop on any discrepancy. A historical fixture string alone does not require a remote branch.

## Protected evidence

Keep the four branch refs below. Their exact names and identities are checked by the historical bootstrap inventory. Their Git objects also have an independent route through the protected preview-rehearsal tags. The existing and partial tags point to tag object `217a485f56726c861f3b71d56f09ec8e3510615d`. The success tag points to `5d3e1d60d03312d48ef13301ac8102c5c82ca3c4`. Both objects target the abandonment rehearsal commit whose only parent is the pending rehearsal commit. Do not create a stale tag.

| Protected branch | Expected commit |
|---|---|
| `review/atomic-transport-19-05-existing` | `2be75fcf6f0c4a3a91407bb802152fc42fe76b7e` |
| `review/atomic-transport-19-05-partial` | `2be75fcf6f0c4a3a91407bb802152fc42fe76b7e` |
| `review/atomic-transport-19-05-stale` | `e44bb5764d15d0db29f50b56b2b074449a0d60e2` |
| `review/atomic-transport-19-05-success` | `e44bb5764d15d0db29f50b56b2b074449a0d60e2` |

Seven branches remain after the seven candidate deletions. Reaching three would require separate approval for evidence migration and changes to branch protection. This cleanup does not alter GitHub rules, protected refs, workflow permissions, or the production release.
