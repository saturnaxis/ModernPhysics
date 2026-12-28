# F05 — Differential scattering geometry (v1.3.06.05)

Date: 2026-12-28. Status: candidate only; author acceptance pending.
Base: v1.3.06.04.03; its hosted forced-execution and browser checks still require evidence. The next-subrelease request authorizes candidate development, not a waiver of those gates or asset integration.

## Purpose and provenance
Existing cell 6 (one-based), figure label `fraction-scattered-fig`, `Chapter_4/particle_deflection.png` (Thornton & Rex, 2012) remains unchanged. Original Matplotlib artwork explains the same differential geometry without external visual assets. The textbook remains the historical instructional reference, not the source of this newly generated art. No measured data or experimental detector dimensions are implied. Use the repository license for the original artwork.

- Left: beam viewed end-on, incident annulus between b (red) and b+db (blue), shaded differential cross-sectional area.
- Right: orthographic projection of a spherical far-field detection surface; the red boundary maps to theta+dtheta and the blue boundary maps to theta because the Rutherford angle decreases as b increases. The dashed radii are far-field direction constructions, not curved scattering trajectories. The previous accepted F03/F04 already illustrate those trajectories.
- Detector ring radius r sin(theta), meridional arc r dtheta, and first-order area dA=2 pi r² sin(theta) dtheta; incident cross-sectional area dσ=2 pi b db. Widths are exaggerated and panel scales are independent; numerical angles are illustration parameters only. The right geometry is tilted 21 degrees toward the viewer, so projected meridional lengths are foreshortened. Exact spherical-coordinate boundaries generated from the model, not fitted to the previous picture.
- The example uses normalized coupling/energy a=1, b=1.65a, db=0.65a, arbitrary schematic detector radius. Finite-width areas are not represented as identical to their differential approximation; formulas denote the first-order limit. The detector radius is distinct from impact parameter and closest approach.
- Existing scientific derivation, historical citations, worked examples, assignments, Python checks and reading-time metadata remain unchanged.

## Reproduction and proposed presentation
Run `python tools/generate_differential_scattering.py` from the repository root. Matplotlib 3.10.8 generated the candidate SVG with deterministic hash salt and no date, plus 180 dpi PNG (1638 × 882); intrinsic aspect 9.1:4.9. The 16 pt labels and math, CM mathtext, 2–2.5 pt open arrows and 1–1.25 pt construction strokes follow accepted Chapter 4 standards. White figure background preserves contrast in either theme. Inspected full-size and 700 px preview; recommend available content width up to 900 px rather than original fixed 500 px, subject to author approval. At narrow phone widths the single two-panel figure necessarily scales down; actual responsive layout, mobile legibility and zoom remain integration checks. No theme or CSS changes.

Proposed alt text: Incident annulus between two impact parameters maps to a spherical detector ring between corresponding scattering angles; the larger impact parameter yields the smaller angle. Dimensions show the annulus width, ring radius, angular width and arc length.

Proposed caption: The incident annulus between impact parameters b and b+db maps to the detector ring between scattering angles θ and θ+dθ. Its radius is r sin θ and its meridional width is r dθ. Figure credit: original ModernPhysics artwork; instructional reference Thornton & Rex (2012), retain existing linked reference.

## Author acceptance criteria
1. Annulus and spherical ring geometry, matching boundary colors and angle ordering.
2. Differential dimensions and area labels, far-field construction and physical interpretation.
3. Typography, open arrowheads, visual balance and label clearance.
4. Intrinsic aspect ratio, proposed responsive presentation, and attribution/caption.

Candidate hashes are separate from accepted preservation baselines. Do not change integrated assets or caption without explicit approval. When approved, record the criteria, promote the accepted SVG byte-for-byte, preserve figure label/cross references and notebook science, update reading metadata only if justified by the approved caption, establish protection, and run hosted responsive/strict checks.
