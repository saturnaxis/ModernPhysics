# v1.3.11.02.03 — Upstream security blockers and reconciliation inventory

Author accepted resolver investigation 9610e2abe30c96173fb30dd865e63e5252055cbb, run 53078428455, artifact 18376222990 (19744 bytes, SHA-256 06d486453980b5487826ec298dbfae2f9a2888217335cb3086d9c4813133e12a; upload and metadata agree, archive bytes not independently rehashed). Exact source and tracked integrity passed. All six probes returned exit 1 / ResolutionImpossible: baseline, parser-flex, myst-flex (MyST Parser 3.0.x requires docutils >=0.18,<0.22); jb1-flex and jb1-theme-flex (Sphinx constraints); jb1-ecosystem-flex (Jupyter Book 1 requires Sphinx ~=7.0, incompatible with docutils 0.23.1). Sphinx 9.0.4 also requires docutils <0.23. No compatible candidate found in tested ranges; no candidate installed.

Accepted technical baseline ae471c39c16320114c2a967e1fc9af4686d30e63, run 53077148855, artifact 18376917099: 151 offline tests, 80 comprehensive invocations, six reading-validation tests, protected Ulrey SHA-256 9db4be3e641bf43114649c9268cc93a8fa307a5908b9911f1c478601911aa0ed, tracked integrity, Pango/Cairo prerequisites passed. Setuptools 84.1.0 verified before tests and after scanner installation; GHSA-xmj3-9gf7-h52w and PYSEC-2026-3447 no longer reported. Installed audit retains docutils 0.21.2 CVE-2026-144963 and CVE-2026-144966 (fixed 0.23.1), Pillow 13.0.0 CVE-2026-137940 (no fix reported). Pillow reproduced in figure and Manim audits; latest available in last hosted probe 13.0.0. Full current Dependabot inventory not independently verified.

## Explicit hold

No v1.4.00 consolidation, promotion or release until compatible patched dependency resolution, exact installed-version verification, pip check, all 151 offline and 80 comprehensive invocations, protected asset integrity, all three strict audits without exceptions, authoritative infrastructure reconciliation and explicit author acceptance. Resume dependency work only on evidence of compatible upstream release or independently verified compliant alternative; package availability alone is insufficient. No Jupyter Book 2 migration, forced resolution, vulnerability suppression or repeated unchanged comprehensive builds.

## Authoritative infrastructure inventory

Read-only recursive Git tree comparison (both untruncated) main ddbeb4d4cfd94ef96cde8ef64a16009278c571a6, tree 292bafb5325df549df6404f1b8e46a750c5ea4eb; accepted candidate ae471c39c16320114c2a967e1fc9af4686d30e63, tree 9d84313a963669f371942d1116025445fee2fa7c. Development b9889a1c081368c03f93a59ef8ae3fc456fb3bf7; pages-snapshots 8b62cce48cecd895fe8315b16b7094c373b94b3b. Scope tools/ and .github/workflows/ blobs. Inventory is not semantic reconciliation or full transitive dependency closure.

### Main-only (44)

| Path | Main blob | Candidate blob |
|---|---|---|
| `.github/workflows/comprehensive-pr.yml` | 16ecdb97c0e12e4cc0da2ecf9dcf58d40defae72 | — |
| `.github/workflows/content-recovery.yml` | c459a32bbfb9e97eff9358251d943d93bac8ca44 | — |
| `.github/workflows/live-preview-rehearsal.yml` | 48a6a969d2112cdf5dae6538d6b1d101b687dc31 | — |
| `.github/workflows/publication-recovery-evidence.yml` | b0c7f71c74b79e5510152a15fd2665b29ed4d11d | — |
| `.github/workflows/trusted-bootstrap-evidence.yml` | 853e2c63d19f64d84978e1ca3806f06aeafe336e | — |
| `.github/workflows/trusted-live-executor.yml` | dff216a0ed188e770a0f19d36de1e6cb9b4c23fb | — |
| `.github/workflows/trusted-retention-recovery.yml` | b37cdd0445d788e53a54c4c45e6a24aea7ac73da | — |
| `tools/activation_coordinator.py` | 48ea49663b82afa427ba8bc97ce52cc8a5d3ee3c | — |
| `tools/activation_rehearsal.py` | 0323eb31c8484a9b546486bb9c764d4d45429ab8 | — |
| `tools/activation_runtime.py` | dd40c946b7b705d95a15a07ef4afa09cbabd648b | — |
| `tools/bootstrap_abandonment.py` | d9ee97dc19a04081caad83a42f98da7a0b986588 | — |
| `tools/bootstrap_evidence.py` | b3005c204d8b153736b7f5f1f027a709f06ad3a3 | — |
| `tools/bootstrap_lifecycle.py` | 4c6b4604a1b92d5193dbab10e32f02b24bb96382 | — |
| `tools/bootstrap_operational.py` | 46601ceab75efd806a8c165f5cde1ca13ba3399e | — |
| `tools/bootstrap_resolution.py` | 05d4f76bbb2e5f30340cba3b5a93d3dd80615f5d | — |
| `tools/collect_publication_recovery.py` | 2740963f97344328176fa98d7c1b6d48cfd23024 | — |
| `tools/content_verified_recovery.py` | 8e52c359cc353af10c6ecbc77cc489cbc2f8b0b7 | — |
| `tools/live_disposition_preparation.py` | d31af29865a713f16f3377c8a47d615e374d2b9c | — |
| `tools/live_executor.py` | 540a6ea87118192433cd581e3b99b814a7d3ba61 | — |
| `tools/live_preview_rehearsal.py` | 4566c12ea4cd83cfe48cc45fa23f2b538b86a1ed | — |
| `tools/protected_remote_rehearsal.py` | da19313d793b93254b03ef6e45fc375d9f393fbf | — |
| `tools/publisher_installation.py` | 969069ce83558baf5f420f8f0e1ddcbd7672196a | — |
| `tools/recovery_input.py` | aa8147cdb2385245a0114d268ddd360caae8dfa5 | — |
| `tools/remote_transport_plan.py` | 026ae83a7e7abe8f170fdc9a6fba32818246b239 | — |
| `tools/retention_git_transport.sh` | b39a79d924148b54dc54c9706a0d4a8d5fa6dcbc | — |
| `tools/test_accepted_transport_inventory.py` | ea841244f0e54de7db668c5c8584ad449625b100 | — |
| `tools/test_activation_coordinator.py` | cb33a430cedfaefb29c8b51be5ad0df48c3ffea8 | — |
| `tools/test_activation_runtime.py` | 1ba1745fac7f4455dd4112ee77367aa1bcb97d2e | — |
| `tools/test_bootstrap_abandonment.py` | ebbfea2987799ce31b4baa9a2923c71dad0daa04 | — |
| `tools/test_bootstrap_canonical.py` | fa6c7a3c077feba9a875daeee6a3f107c8cec12a | — |
| `tools/test_bootstrap_evidence.py` | 1ec202cbf3c12eb4658d8a6f7fde8a163c4a28c0 | — |
| `tools/test_bootstrap_lifecycle.py` | c4e82e667975863b3717026f128ea355cd1940a5 | — |
| `tools/test_bootstrap_operational.py` | 5edb15a6717ae2bdc38e6f281da9a0750a9a301e | — |
| `tools/test_bootstrap_pagination.py` | 5fc5496894f0618017607a50b2d1b436ed56da06 | — |
| `tools/test_bootstrap_resolution.py` | 6c619a2e07015d4d795fb9599cdbc63a27e0e012 | — |
| `tools/test_bootstrap_waiting.py` | 81067c7051bd0aa032e7f3bdc1e9a00ee86e7c4e | — |
| `tools/test_content_recovery.py` | f2cd74a02bd058343b70af8ef72dede26b69f0e4 | — |
| `tools/test_live_disposition_preparation.py` | 245e3316517201568c0c521f32da70323787645b | — |
| `tools/test_live_executor_candidate.py` | fcf61f962389b0f1a0a83c6486e77205a84d79f8 | — |
| `tools/test_protected_ruleset_evidence.py` | 0dde7bae0846303e45ef9f86ce33c35f9e667a60 | — |
| `tools/test_recovery_input.py` | ac755ff8d065c1219d42472c2792319bd11e05fc | — |
| `tools/test_remote_transport_plan.py` | 95eb42771cf23996e7697b135bc81bb82a46b8d2 | — |
| `tools/test_retention_git_transport.py` | c3678ffaffd1e74427cc1cad81d07214a70a8614 | — |
| `tools/test_retention_installation.py` | 51593a87b6a6bdb81f4ec29dd5846b4744b28592 | — |

### Divergent shared (19)

| Path | Main blob | Candidate blob |
|---|---|---|
| `tools/authoritative_reconciliation.py` | 19ca529c55bc9ed704c6bf7289f64695f653a1c9 | dc785d9721e9bd5ef0ad0aa55dd4132437a3f8d7 |
| `tools/check_book.py` | a351bc2a44fefc1b55d042ae86f4206dad4e3729 | ac82ee2ed376fd22d7d16a2c2821d0792e7db8e2 |
| `tools/check_candidate_lifecycle.py` | bf747916f18396ea94a8a405e60d4fc7bb805ec5 | 2f77749232cee3cd0da018383be1fd701cb521bb |
| `tools/deployment_evidence.py` | 27b27b07ede347517c6d530abcbcb5a07fdab96b | 25cbde71a284c8ef11b32393ef60ccfe469f78d1 |
| `tools/live_retention_rehearsal.py` | 4536f6b10b63b4c45a844e65d27749d079fa69ab | 5529fdd8e6ba24978ad61173f1f8bcc98c6073a9 |
| `tools/moseley_interactive_history.py` | 83e62df5c24f69fb7551c22a5048d2925bd97a1f | fd0856bbec42721d76dedd86a565909ca858d887 |
| `tools/preview_integration.py` | 9cc2eb49d47071652f9d080807c2167b5ff81e32 | bfa302c07d173d1313793571c0b791c469429a62 |
| `tools/preview_transaction.py` | be65b4a7469ed82b1b77a2c9fa3e666ed4d540f3 | a36eeb3ea20c3726c87e8131f85a559584fe2085 |
| `tools/run_focused_validation.py` | c95d802441a70f9ec3225986683f9fc5687204ae | de15066f0d7c57c78293b62c24bbb0a82e70ae89 |
| `tools/test_browser_suite_runner.py` | 2fc474eb46a2f028dd2b480d259ee31f305d423b | 5825d223a4f9e9e97c092d3b262e2a31320c4118 |
| `tools/test_code_wrap_browser.py` | d5d99e1304b93501de02034debe6ea83474999e0 | bece038a30c3c2eca6c5bbfdbfaf9837c35d5ed8 |
| `tools/test_contents_layout.py` | fec24a6c74e5f09bce7b19741795b45134847b89 | 51d6b5355b84565b39ed78cf6b7806ffbafaa2ba |
| `tools/test_preflight_runner.py` | 72065dafa8f7fd0f108ca0fe3d45c701e5d627b8 | 0fe1e5f99da776db2eda0959b9669a78f39c0dbe |
| `tools/test_reading_browser.py` | 5d95818056e6c92ff481884ee9e2ae48d0fc2175 | ee971bcd9115b26b7774cc42565050e7ec6a49c9 |
| `tools/test_reading_metadata.py` | b3cb618ca9ef3f61c00dbc218f8b27cfeb2054b6 | 12a8b20eabe7893d6c1c30730ee065e1d33bc3e8 |
| `tools/test_reading_validation.py` | 75c75f82e0d74f274ccea4bf8ad55c24c9d62433 | 593b639b7becb1ef520392c6f881c8fd713f2d23 |
| `tools/test_release_notes.py` | be73f95da4e23405a51e2b03756170a6a876f855 | aeebf87cb3313e0ece8e8b917e26fd308a50798f |
| `tools/test_trusted_publisher.py` | df2803e245cd77f1a0fd6b13a765a8ca1f597b71 | 0b658bc47af780af283eca24b0481733428969e9 |
| `tools/trusted_publisher.py` | aa30a0477a3c811a47c72bf22c473aa7afe2e991 | 0e019b5160f98b3c50252911e348f1ab9c806e63 |

### Candidate-only (53)

| Path | Main blob | Candidate blob |
|---|---|---|
| `.github/workflows/focused-development.yml` | — | cc1a65cad1b37d76e49053c17d6e0b9f163e583e |
| `.github/workflows/milestone-acceptance.yml` | — | 0f3bd9ffbf6984bb422cb2ba12d8c2bf52b9100e |
| `.github/workflows/performance-acceptance.yml` | — | 1d2e1ecd86c7a48e25ad8281e3f25664d4186b7c |
| `.github/workflows/preview-fast-track.yml` | — | a7d8ba26410adcf0cb62fa0e64024275b4cb3748 |
| `tools/authenticated_rehearsal.py` | — | d7dff269b42974d9bb2c7c22fb83c2220f5c62d6 |
| `tools/browser_evidence.py` | — | f55fce61a59912aa4ec33b8a95ea9013c9f543e8 |
| `tools/browser_evidence_hardened.py` | — | 52c0e153b95c257a8b0a0e25d09ec4d80d21ddaa |
| `tools/browser_execution_binding.py` | — | 94338691894bcc23c5e66ae17d57af693300e50b |
| `tools/build_book_isolated.py` | — | 0add56f8babcf7390f510ff91ecddbaff9f4d70b |
| `tools/chapter_certification.py` | — | 56cbd21eb51e32b9c972b9cfd6f82cb600a69a14 |
| `tools/chapter_evidence.py` | — | 031b049ede25bea82ffa35250131ecbbae1c2f70 |
| `tools/chapter_fingerprints.py` | — | eee2a3055e9ed06c0fd7756601f110edab341925 |
| `tools/chapter_inventory.py` | — | b2c45501999a90645fda51855ba9090837ca4ab3 |
| `tools/chapter_receipts.py` | — | 353a2141674bd139b389533b632996d3b88fb9b4 |
| `tools/check_classical_collapse.py` | — | 5987c451266ddcaf76a6dbe642de5527549bec6d |
| `tools/check_franck_hertz_video.py` | — | e1549428c3dbf7c15fa2d1033cbea851f25e367d |
| `tools/check_historical_hertz.py` | — | 5487c33dda05fc18d46b7b72eae377b36112f722 |
| `tools/dependency_selection.py` | — | 1708a4274ed11cac5cf83474d4445e5d72d92e8f |
| `tools/dependency_selection_review.py` | — | 8825cb1246fd2eee59f8cc1973a45da4a8696b93 |
| `tools/focused_selection.json` | — | 631265f1c717b8309408d17d255a658f26d6ec32 |
| `tools/generate_franck_hertz_video_preview.py` | — | bb2514c9f22df69eea4020fb5d1eefd2d3d5483f |
| `tools/native_rehearsal_approval.py` | — | e76dfbfd662d74c7e729e2a83b2b800e55adb2d1 |
| `tools/performance_acceptance.py` | — | 85e21d364d4766d48cd7dc28efd88ac285b74490 |
| `tools/permanent_snapshot_bootstrap.py` | — | 51e83b96cb4fd7727c99994d910536a53514eed1 |
| `tools/prepush_validation.py` | — | 1857b29ddcab6557fc08862a631387d61dfdb205 |
| `tools/snapshot_transport.py` | — | 7c71ea4e718beb9768b54f4cb639bfbc333759d0 |
| `tools/test_authenticated_rehearsal.py` | — | 452cc6de4e3bf0479014c2daedeab9d1301d1e03 |
| `tools/test_authoritative_reconciliation.py` | — | bac77592a4e5ee34fdd34c51f46fc52daeb6267a |
| `tools/test_browser_evidence.py` | — | a5f6c115b81cd9326a7992caf54060d9273e495a |
| `tools/test_browser_evidence_hardened.py` | — | 1d876e60c219fd6eff4d5b64041e8b068e5265c2 |
| `tools/test_browser_execution_binding.py` | — | 8799153f08d364cfd85da01050a9613ca5e1a22a |
| `tools/test_build_book_isolated.py` | — | 9dc78b0ea76be062cc1adfe6a4e468c7edc6e979 |
| `tools/test_chapter_certification.py` | — | 3ccb65862e37a7478b4f9b0586e09ba9cf0949c3 |
| `tools/test_chapter_evidence.py` | — | 3158c94d7b3e688256f9b15316927812d9133feb |
| `tools/test_chapter_fingerprints.py` | — | 1fbe095071dc96b000dca6960a1443fc6bf4258a |
| `tools/test_chapter_inventory.py` | — | bbf6027530859f47750583148eb4a810885c6b7f |
| `tools/test_chapter_receipts.py` | — | a3a5abcc00ac8b1bf9d0e2a0fd31a93516cce6de |
| `tools/test_dependency_selection.py` | — | eb105f23ff0e2ad1347aa87493fa7bde0cb6bbb0 |
| `tools/test_dependency_selection_review.py` | — | 6b7cc405fe037eb5d5dae7c1d7b7071f142d8cb6 |
| `tools/test_deployment_evidence.py` | — | c11fed790eb04a05152f972cd0c27a257f3ed5e3 |
| `tools/test_focused_validation.py` | — | db6bdaa1b88e7ad21706aea916ed3f1b69417e2f |
| `tools/test_franck_hertz_video_candidate.py` | — | 05011fb5b58b2bc91decb7cebd1262b3b096a59b |
| `tools/test_milestone_audit_contract.py` | — | adf7bbcafc87d27a4b90c6fbc211aeb22aabdb32 |
| `tools/test_performance_acceptance.py` | — | 6c137ed3b7749d88b51ffb088ae5274bf2ab6c67 |
| `tools/test_prepush_validation.py` | — | 805c153913e30b55e16af03f3d2d95cbdd242974 |
| `tools/test_preview_integration.py` | — | 388fad393f80f919828f7ec1f66dbd3db63cfc99 |
| `tools/test_preview_transaction.py` | — | 909b50f66d677496155c4e51ab0ce12e959116de |
| `tools/test_production_bootstrap.py` | — | ad2c3beae19fc8d7e30cbdc0c0fd87a5858137b4 |
| `tools/test_retrieve_preview_candidate.py` | — | 971f80fa18d0f838566a08033f3557c6d3510a45 |
| `tools/test_snapshot_transport.py` | — | b0144ba54cd98f539f9c43d9fe02b62b01397c32 |
| `tools/test_trusted_preview.py` | — | 9609798bbe6824f1c37d1cbd5ed849f091dc957b |
| `tools/test_validated_artifact.py` | — | 133310e03f0eee6b64092fca2a66fd970338bbd5 |
| `tools/validated_artifact.py` | — | 1cadd7ca8077b08665ba11f7c2a0779b6435fde6 |

## Reconciliation order

1. Preserve main-only trusted recovery, activation, retention and PR workflow contracts; inspect imports, shell calls, permissions, triggers and exact source checks before any integration. No blind merge.
2. Reconcile divergent publication and transaction tools against authoritative main semantics while preserving candidate instructional history, protected asset checks, local validation and accepted tests.
3. Reconcile reading and browser tests, protected build isolation in authoritative pages workflow, manifest inventories and strict security audit prerequisites. Preserve full milestone gates; evidence reuse remains suspended.
4. Retain candidate-only instructional and local validation tools; isolate diagnostic workflows from publication. Verify full dependency closure, exact manifests, all accepted tests and protected fingerprints, rulesets, tags and snapshot retention before author approval. No executable changes in this documentation release.
