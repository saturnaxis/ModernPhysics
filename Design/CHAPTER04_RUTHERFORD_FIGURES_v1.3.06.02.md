# Rutherford static figure candidates

Author acceptance pending. No notebook integration. Generate with `python tools/generate_rutherford_figures.py` from the repository root. SVG and PNG are in `Design/candidates/rutherford/`. Original artwork generated from the v1.3.06.01 reference model; instructional inspiration: existing HyperPhysics figures (retain their links in eventual captions). No external image pixels reused. White background deliberately preserves contrast in either theme; intrinsic aspect ratios 10:4.5 and 10:4.2. Nucleus marker is schematic, not to scale. Distances are normalized by a, with no numerical axes needed for these geometric diagrams.

F03 (`alpha-scattering-fig`): incoming +x, positive b, b/a=2.5; z-prime along periapsis and momentum change; theta between incoming and outgoing asymptotic directions, phi measured from z-prime (positive on outgoing side as in chapter). Separate equal-magnitude momentum triangle with delta p from initial tip to final tip. The dashed ray through the nucleus represents outgoing direction, not the displaced trajectory asymptote. Candidate caption: Repulsive Coulomb scattering produces a hyperbolic trajectory. The impact parameter b is measured from the undeflected path, and the closest approach lies along z-prime, parallel to the momentum change. The momentum triangle relates the scattering angle to the impulse. Figure credit: original ModernPhysics artwork, inspired by HyperPhysics (http://hyperphysics.phy-astr.gsu.edu/hbase/rutsca.html).

F04 (`impact-parameter-fig`): five independent trajectories at b/a=0.55, 1, 2, 4, 6; detail b/a=2.5. Candidate caption: At fixed incident energy, decreasing impact parameter increases the scattering angle. The distance of closest approach differs from the impact parameter. Figure credit: original ModernPhysics artwork, inspired by HyperPhysics (http://hyperphysics.phy-astr.gsu.edu/hbase/Nuclear/rutsca2.html#c5).

Review both candidates for geometry, typography, arrows, labels, aspect ratio and instructional clarity before integration. No changes to existing scientific exposition or accepted assets. Right-side 78/2/20 interactive layout remains required for next stage. Hosted rendering and actual mobile legibility pending.


## Typography revision v1.3.06.02.01

16 pt text and math, 14 pt tick defaults (axes hidden), 2.5 pt trajectories, 2.2–2.5 pt open arrows, 1.15 pt construction lines. Shift labels and one outgoing arrow along its existing trajectory to avoid collisions; shorten F04 explanatory annotation. Original geometry, model parameters, panel sizes and aspect ratios unchanged. Author acceptance pending.

## Author acceptance recorded in v1.3.06.02.02

Author explicitly approved F03 typography/math labels, F03 vector arrows/trajectory thickness, F04 typography/math labels, F04 directional arrows/trajectory thickness, and label placement/proportions. No requested revisions. Candidate source, model and four graphical assets protected by CHAPTER04_RUTHERFORD_BASELINE.json. Hosted acceptance and notebook integration remain pending.
