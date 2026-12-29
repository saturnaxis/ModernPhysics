# Franck–Hertz simplified interactive candidate — v1.3.07.02.01

Author feedback: the first candidate has too many parts; simplify and combine historical current and collection fraction graphs. This is a revision request, not acceptance of the original candidate. Reserve v1.3.07.02.02 for acceptance and integration only after explicit approval of the revised candidate. 
   
[Revised standalone preview](candidates/franck-hertz-interactive-v1.3.07.02.01/franck-hertz-interactive.html) · [Exact proposed F11 tabs](candidates/franck-hertz-interactive-v1.3.07.02.01/proposed-F11-tabs.md).

## Presentation changes

- Combine the two plots into one shared accelerating-voltage axis. Historical markers remain on their original 0–350 arbitrary-current-unit scale (blue left axis); the analytic model uses its independent 0–100% collection axis (teal right axis). The original 29 marker coordinates remain unchanged. Red vertical marker identifies the selected voltage. Compare spacing, not absolute current magnitude or ordinate equality. No normalization, fitting or synthetic measurements.
- Retain a compact apparatus and three concise readouts (kinetic energy while playing / grid energy when complete, excitation count, outcome). The model fraction appears once in the graph legend. Remove the automatic sweep (manual voltage slider already covers the full range), redundant control heading and duplicate status text. Keep accelerating/retarding sliders, electron play/pause, reset and optional collapsed model assumptions. Status updates remain available to assistive technology. Preserve 78/2/20 layout, phone stacking, light/dark and same-origin resizing.
- Model script, excitation threshold, collection criterion, illustrative energy spread and all historical data are byte-for-byte unchanged from v1.3.07.02. Exact original candidate files, registry, tests and proposed native F11 tabs remain unchanged. No production notebook, artwork, references, CSS, reading metadata or dependencies edited.

## Acceptance criteria

- [ ] Combined graph and independent color-coded axes (historical marker vs model line).
- [ ] Simplified controls and compact apparatus/readouts; retained scientific model and data.
- [ ] Typography, layout, responsive behavior and accessibility.
- [ ] Proposed static-first native F11 tabs, exact accepted artwork, caption, historical source and fallback.

## Verification

Three new tests: deterministic generation, exact prior scientific script and proposed tabs; scope/registry checks; independent marker/curve coordinate checks and UI state fixture. Original five candidate tests retained and passed. New hosted browser gate retains 16 responsive/theme/zoom combinations, title bounds/overlap, play/pause/reset and iframe activation and expansion; local Chromium executable unavailable. No visual browser success claimed. All 177 prior protection requirements remain. No integration, deployment, consolidation or agentic handoff.
