# Final publication recovery and consolidation

Pending journal e167f22d08cce7a184c727bbc29b81bd516ee396, run 53023448382, combined artifact 18354576039. The native receipt is missing. Public byte equality is not a substitute for authenticated native deployment identity. The collector performs GET requests only, retains errors and fingerprints, and cannot authorize reconciliation.

## Migration plan
Use IntroPhysics development-preview.yml and pages.yml as the reference: unprivileged exact-source validation and artifact creation; trusted publisher selects exact successful current development artifact; preserve retained production bytes; upload with actions/upload-pages-artifact@v3 and publish with actions/deploy-pages@v4. Retain exact combined tree and successful action evidence after deployment. Recheck both branch heads before deployment. Serialize publishers, reject stale candidates, and block publication while a previous outcome is unresolved. Keep milestone-only production updates and all 80 comprehensive invocations. Do not enable the new publisher until pending recovery is accepted. No custom POST or fabricated native receipt.

Target main, development, pages-snapshots. Inventory branch ancestry and protected tags before retirement; preserve unique commits and historical evidence. No deletion in this release candidate.
