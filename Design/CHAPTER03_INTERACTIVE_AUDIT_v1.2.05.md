# Chapter 3 interactive audit — v1.2.05

Baseline: supplied main snapshot plus incremental v1.2.01–v1.2.04 archives. Patch relative to reconstructed v1.2.04.

- Hydrogen: chapter R_H, vacuum wavelengths, n=1–5, k=n+1–20; series limit is separate from finite lines. Visible band 400–700 nm per chapter. No relative intensity or fine structure. Default Balmer alpha.
- Compton: free electron at rest, 1–1000 keV, 0–180 degrees. Stable half-angle calculation, relativistic recoil, vector momentum scale normalized per state. Zero recoil angle undefined. No cross sections or bound-electron modeling. Default 25 keV, 90 degrees.
- Both: native controls, reset, theme selection, SVG description, direct links and static-first tabs. Optional crossed-field/X-ray activities deferred to avoid unnecessary duplication.
- Corrected malformed iframe title attributes in v1.2.04 integrations; links now outside the iframe. Existing HTML simulation files unchanged.
- Preservation: only notebook cells 12, 15, 22, 42 (zero-based) modified; all figure/glue blocks identical, all other cells identical. No other chapter, assignment, stored output or media asset modified.
- Verification: existing Node physics suite plus five series and 724 Compton states; source and release-note checks. Browser suite extended to test keyboard reset, endpoints, themes, overflow and all four rendered tabs. Local Chromium launched but administrator policy blocked HTTP and file navigation. Jupyter Book CLI unavailable. Hosted build and browser checks plus author visual acceptance remain required; no deployment performed.
