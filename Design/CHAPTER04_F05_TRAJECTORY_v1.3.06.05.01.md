# F05 beam trajectory refinement — v1.3.06.05.01

Date: 2026-12-28. Base v1.3.06.05. Author explicitly approved all four original criteria (incident annulus and spherical detector geometry; differential dimensions and mathematical labels; typography, arrows and graphical balance; proposed presentation width and attribution). Pending criteria: none for the original figure. Requested revision: "There should be an example trajectory from the beam."

## Change

Add one dark green representative alpha-particle trajectory, with open arrows in the incident and outgoing directions. The gray beam-axis construction stays dashed; the incident arrow and label now identify the physical path rather than suggesting a head-on path through the nucleus. All original ring dimensions, boundary colors, labels, typography, figure proportions, panel scales, footer and proposed credit retained. Left panel is pixel-identical. Green distinguishes a representative interior trajectory from either boundary.

The curve is the exact repulsive fixed-center Coulomb solution from the existing Rutherford model, b_example=2.25a between the approved annulus limits 1.65a and 2.30a. The finite spherical detector radius for illustration is 18a, scaled uniformly to the existing schematic radius R=3 with the same orthographic view. The incoming trajectory approaches the beam asymptote; its outgoing hit at approximately 55.3 degrees lies within the shaded detector band (approximately 47–62.4 degrees). The asymptotic scattering angle is approximately 47.9 degrees, also within the band. The difference reflects finite-radius position versus asymptotic velocity direction, not a new experimental parameter. Widths are exaggerated as before; the dashed radial boundaries illustrate the far-field differential geometry. No notebook exposition or numerical exercise changes.

Reproduce using `python tools/generate_f05_trajectory.py`. Versioned assets: `Design/candidates/rutherford/F05-differential-scattering-v1.3.06.05.01.svg` and PNG. The original generator and original figures remain protected by the existing candidate registry; the new revision has its own fingerprint registry and additive tests. New trajectory follows the accepted 2.5 pt path and open arrow conventions. Original proposed credit and width retained; add a short trajectory clause to the proposed alt/caption only during approved integration.

## Acceptance

Only the new representative trajectory requires review. Verify path direction, visible deflection, termination within ring, legibility and balance. Prior criteria remain explicitly accepted; revised overall asset not yet accepted, and existing fraction-scattered-fig remains published. No actual browser or hosted build acceptance implied. Next v1.3.06.05.02 integration after author approval; preserve static accepted assets, all previous checks, notebooks and reading metadata.
