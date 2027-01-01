# Branch retirement inventory

No deletion authorized by this inventory. Retain main and pages-snapshots; migrate current chapter development to development only after exact-head and workflow checks. All other branches require ancestry or immutable tag custody verification and open PR review before retirement. Protected rehearsal branches require separate ruleset authorization.

| Branch | Exact head |
|---|---|
| development/focused/chapter04-validation | a02af0b79fd2eb6acd1ea7824f5bcb3757a1cc66 |
| development/focused/live-preview-activation-review | aa17d5de51ff420c429484282eca097a28f61b23 |
| development/focused/preview-fast-track | d4ba146f09d631f5d0258ca01867cd78dbc3ee7f |
| main | 0f54c0cc93975ceb07c349ab05f8eb61a24c4ffa |
| pages-snapshots | e167f22d08cce7a184c727bbc29b81bd516ee396 |
| review/activation-credential-fix | 0e2b2b979251a50a3d83717fc7ed0d64519e7153 |
| review/atomic-transport-19-05-existing | 2be75fcf6f0c4a3a91407bb802152fc42fe76b7e |
| review/atomic-transport-19-05-partial | 2be75fcf6f0c4a3a91407bb802152fc42fe76b7e |
| review/atomic-transport-19-05-stale | e44bb5764d15d0db29f50b56b2b074449a0d60e2 |
| review/atomic-transport-19-05-success | e44bb5764d15d0db29f50b56b2b074449a0d60e2 |
| review/bootstrap-abandonment | 0406bf65169a2f5d686aea9a46fdaa87a7457e24 |
| review/bootstrap-canonical-pagination | 5ac660e5c1510bf15025858f4afe2e378a91f14c |
| review/bootstrap-evidence | 0473bc1f98d0c6cce45470ca69635b404a101911 |
| review/bootstrap-lifecycle | c77805e8ecf2f89487aac477162b79a536ac38d5 |
| review/bootstrap-operational-safeguards | e8b015f1bf154cf869952bbf429d099c348a1401 |
| review/bootstrap-pagination | 8736d54889e8436e38a48ab051e3020abbeaf5c0 |
| review/bootstrap-resolution | 97032a29478210f1640b6e654c627ce756074198 |
| review/bootstrap-waiting | 9d7465a8ee95cb88bd8ab9accade70ea43d6b253 |
| review/live-preview-publication | bd87491bfb0198bc35589f1fd346a1b89ded052c |
| review/publication-recovery | 155d4be3bcc0fcd3b44888c8c6ba7fafaef613df |
| review/recovery-input-hotfix | 796d0242f22ce737c3d0cecb1dcb5d3ffcc271f7 |
| review/retention-credential-hotfix | 6446426471742d8aee0db4b5a9efefb138842653 |
| review/trusted-retention-installation | 824095da46c3c4e70731a03ab9fc061a068d8a28 |

## Reachability audit
At review head 136ba5b5e758b80067e79f233020fd30cda9bf90, all thirteen historical implementation review heads are ancestors of installed main 0f54c0cc93975ceb07c349ab05f8eb61a24c4ffa. Both earlier development heads are ancestors of a02af0b79fd2eb6acd1ea7824f5bcb3757a1cc66. Existing/partial rehearsal heads are ancestors of pending journal e167f22d08cce7a184c727bbc29b81bd516ee396. Stale/success rehearsal heads e44bb5764d15d0db29f50b56b2b074449a0d60e2 diverge but are exact targets of three retained annotated tags (217a485f56726c861f3b71d56f09ec8e3510615d and 5d3e1d60d03312d48ef13301ac8102c5c82ca3c4). All nine protected tags resolved to commit objects. Retain PR18 until merged. Recheck rulesets, open PRs and exact heads before deletion; no deletion authorized.
