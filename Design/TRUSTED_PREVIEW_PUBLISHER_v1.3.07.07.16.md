# Trusted preview publisher — v1.3.07.07.16

Status: **inactive implementation**. This release cannot deploy. The only new manual
workflow is read-only, checks out the independently trusted default-branch source,
and rejects development refs. It is not installed on main in this release.

## Trust boundary and sequence

1. An operator independently approves an exact candidate source, run, attempt,
   artifact ID and published digest. These are not taken from candidate files.
2. The trusted publisher retrieves authenticated run/artifact metadata, checks
   the fixed repository/workflow identity, downloads without forwarding the
   GitHub token to the blob host, validates the archive, then checks metadata
   again. Exact source and all 80 trusted command entries are required.
3. In a disposable journal, stage only a fresh pending transaction under the
   local publication lock and CAS. Verify the independent production manifest
   anchor and all 325 files before copying. Check exact combined inventory.
4. Verify combined artifact metadata for the independently trusted publisher
   run, read back its bytes and hash every regular file. ZIP/tar format is a
   strict fixture contract until live Pages verification. Create local intent
   only after that check, then retain a canonical pre-submission record
   independently of a later submission receipt. The disabled create-only
   preview-intent namespace is separate from existing preview-retention records.
5. Recovery requires independently held candidate approval, tag identity,
   bundle digest and intent digest. A missing receipt is an unresolved state,
   not permission to resubmit. Existing receipt and reconciliation tests remain
   intact; no authoritative finalization occurs here.

## Activation blockers

The real pages-snapshots head 2be75fcf6f0c4a3a91407bb802152fc42fe76b7e is a
pending initial bootstrap with no authoritative deployment. The coordinator
rejects nonempty prior snapshots rather than retrospectively attaching intent.
A separately authorized bootstrap transition and live CAS protocol are required.
Do not force-update or mark it committed. Hosted concurrency must cover the
whole transaction, not merely staging. Independently protect retention tags
against updates/deletions and establish externally held trusted digests.
Before activating, verify exact GitHub Pages archive, deployment submission,
generic/native receipt and outcome contracts, and complete preview URL/media
and Colab audit. Install trusted code on main only with explicit authorization
and a mechanism preventing unintended production deployment. Actual publication
remains disabled, and existing production workflow is unchanged.

## Validation

Run python tools/test_trusted_publisher.py and python tools/test_deployment_evidence.py.
Development CI runs both plus the unchanged comprehensive manifests.
