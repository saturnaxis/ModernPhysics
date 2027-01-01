# v1.3.07.06.06.03.01 — Authenticated Evidence Retrieval and Archive-to-Receipt Binding

**Release summary:** Record successful hosted workflow 52765412893 and published artifact 18246199103 digest. Add read-only authenticated GitHub retrieval, pinned workflow blob comparison, archive byte digest verification, bounded in-memory receipt extraction and strict schema tests. No issuance or production gate changes. All 80 invocations retained.

The trusted workflow blob must be supplied independently of the receipt and registry. Blob equality does not prove historical branch protection; trusted policy and actual hosted retrieval integration remain outstanding. Storage redirects are restricted to Azure blob hosts; other providers fail closed. No real production receipt exists. Synthetic archive tests only; authenticated network path not exercised. Next .03.02 dependency completeness/rebuild stability; .03.03 issuance/persistence; .04 shadow selection. Prior artifact digest recorded from published metadata; independent byte verification not repeated here.

### Corrective commit — v1.3.07.06.06.03.01

Workflow 52767116003 failed source validation on the seven-component VERSION; diagnostic artifact 18247963735 (published SHA-256 2635557bd0091a1010a4da3e2e9ed70c99b72a55d58a94a62b229aa51f60aaa4). Retain VERSION; accept up to seven components, reject eight, retain milestone gates. Correct urllib local import shadowing and add mocked retrieval, token isolation and redirect/provenance tests. No production issuance. Full parser audit limited to inspected files; hosted execution pending.
