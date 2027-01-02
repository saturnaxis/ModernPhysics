# Chapter 5 static figure development plan — v1.4.07

Status: proposed, awaiting author approval. Accepted instructional source: 51424d1ed1c6222e6622778b3b120ce24d3a0f8e. No instructional or asset changes in this planning record.

## Existing inventory

| Source cell | Existing asset | Proposed disposition |
|---|---|---|
| 1 | vonLaue-schematic-fig (PhysicsOpenLab apparatus photograph) | Retain authentic photograph and attribution; optional original geometry companion F01 |
| 1 | salt-crystal-fig (PhysicsOpenLab NaCl Laue diagram) | Retain experimental evidence and credit |
| 1 | bragg-planes-fig (OpenStax) | Original crystal-plane schematic F02 |
| 1 | scattering-schematic-fig (OpenStax) | Original Bragg path-difference schematic F03 |
| 1 | Bragg-spectrometer-fig (Hyperphysics, local braggspec.png) | Original instrument schematic F04 |
| 12,14,16,29 | Executable phase, superposition, Gaussian packet, box plots | Preserve code and outputs; no replacement in this stage |
| 15,17 | Three existing wave packet/dispersion GIFs | Preserve; assess in v1.4.08 |
| 18 | double-slit-fig (OpenStax) | Retain original image and credit; optional original geometry companion F07 |
| 28 | standing-fig (OpenStax air-column analogy) | Original air-column standing-wave schematic F09, preserving open-end boundary conditions |

## Proposed original figure inventory

| ID | Location | Purpose | Priority |
|---|---|---|---|
| F01 | X-Ray Scattering | Laue transmission geometry, incident beam, crystal, detector | Optional companion |
| F02 | X-Ray Scattering | NaCl lattice and two plane families, distinguish plane spacing from nearest-neighbor distance | Core |
| F03 | X-Ray Scattering | Bragg reflection geometry, theta measured from planes, two d sin(theta) path segments | Core |
| F04 | X-Ray Scattering | X-ray source, collimation, crystal rotation theta, detector rotation 2 theta | Core |
| F05 | Bohr quantization | Standing matter-wave phase closure, integer circumference wavelengths; not literal electron trajectory | Core |
| F06 | Electron Scattering | Davisson–Germer apparatus and explicitly defined angles; defer numerical angle mapping until scientific ambiguity resolved | Conditional |
| F07 | Waves or Particles | Double-slit geometry, separation, screen distance, observation angle; retain experimental fringe image | Core |
| F08 | Uncertainty Principle | Qualitative localization versus momentum spread; avoid duplicating existing Gaussian plot | Optional |
| F09 | Particle in a Box | Open-open air-column displacement modes with antinodes at ends; distinguish from box wavefunction nodes | Core |

## Implementation sequence

1. Author approves inventory and visual priorities.
2. Prepare original reproducible Python vector/plot source and approximate visual previews; iterate before committing. Use established ModernPhysics figure typography, accessible contrast, captions, alt text and mobile-safe labels. Preserve existing figure labels and cross references for replacements; new labels unique. Preserve original asset provenance in design record.
3. Batch approved figures and integration into one development cycle (v1.4.07.01 proposed). Audit new paths and dependencies; use existing planner, fail closed to comprehensive validation when uncertain. No gate changes without explicit approval.
4. Verify geometry, scientific invariants, deterministic regeneration, source/asset identity, reading classification, responsive layout, light/dark presentation, unchanged code/outputs and unrelated assets, exact preview publication and production fingerprints. Author visual approval then formal regression acceptance per existing roadmap. The v1.4.06 exception does not extend to this stage.

No new GIF, Manim, JS, scientific corrections or production promotion. F06 is blocked on angle convention review; F01/F08 optional. Existing remote media availability and original figure rendering not verified during planning.
