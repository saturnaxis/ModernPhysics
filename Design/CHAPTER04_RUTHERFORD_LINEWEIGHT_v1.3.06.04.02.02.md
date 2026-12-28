# Rutherford interactive line and marker refinement — v1.3.06.04.02.02

The author confirmed that the revised text was fixed and requested a corresponding linewidth and markerscale adjustment. The new candidate retains the prior 22/18 SVG-unit titles/ticks, 1 rem control and caption font, fixed x=[-160,150] fm and y=[-25,160] fm viewport, 2 SVG units/fm equal scale, 720 × 450 outer viewBox, 78/2/20 arrangement and mobile stacking. No science changes.

## Graphic parameters

| Parameter | Prior | Revised |
|---|---:|---:|
| Main curve and direction stroke | 2.5 | 3.5 |
| Impact/asymptote/closest construction stroke | 1 (default) | 1.5 |
| Grid stroke | 1 (default) | 1.2 |
| Closest-approach point radius | 4 | 5.5 |
| Nucleus schematic marker radius | 6 | 8 |
| Open arrow marker viewport (effective SVG units) | 22.5 × 22.5 | 31.5 × 31.5 |
| Outgoing directional segment target length | 24 | 30 |

All widths/radii are SVG units. The open arrow uses the previous local shape, with explicit user-space marker viewport 31.5 × 31.5 and rounded joins/caps to retain open visibility and avoid clipping at the marker boundary. Keep construction dashes subordinate with proportionately increased dash spacing, and retain light grid opacity. Shift the closest-approach label down by seven SVG units to maintain circle clearance near head-on incidence. The marker sizes remain schematic display choices rather than a change to the physical model.

## Verification and preview

The --lineweight test mode checks the previous candidate hash, model/control identity, old typography and physical viewport geometry, line and marker scale, conservative label boxes and point-marker clearance, all 7,171 discrete impact parameter/energy settings, full arrow vertex bounds including its rounded stroke, and continuous visible trajectories. At worst the periapsis center retains 49.08872 SVG units clearance; outgoing arrow minimum segment is 30.00005. The independent 90 JS/Python comparisons and existing default and typography candidate modes remain required. The browser --lineweight mode extends the prior checks for stroke, circle and marker attributes, all 12 viewport/theme/contraction cases. Browser executable unavailable locally; full browser verification remains required in CI.

Open Design/candidates/rutherford/rutherford-interactive-v1.3.06.04.02.02.html. Reproduce plot-only comparison from the actual inline rendering with node tools/export_rutherford_viewport_preview.js comparison.svg --lineweight and inkscape comparison.svg --export-type=png --export-filename=comparison.png. It compares the default and maximum closest-approach y settings in light theme, not a live browser screenshot.

## Author acceptance

- [ ] Trajectory and open arrow linewidth and scale balanced with larger labels.
- [ ] Closest-approach and nucleus markers visible, balanced, and clear of labels.
- [ ] Subordinate impact/asymptote/closest construction lines and grid.
- [ ] Overall viewport, typography, right-side controls, and responsiveness remain acceptable.

Explicit acceptance of the latest candidate is required before v1.3.06.04.03 integration. Previous candidates and all 64 accepted fingerprints are unchanged. No deployment, consolidation or agentic handoff.
