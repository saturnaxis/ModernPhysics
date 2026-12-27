# Chapter 3 interactive audit — v1.2.04

**Release summary:** Integrate the existing blackbody simulation and a new quantitative photoelectric-effect activity with Chapter 3 media and automated physics checks.

## Baseline and integration

Cumulative changes relative to v1.2.03 include the subsequent v1.2.03.01
narrative revision and changelog-format correction, which were already present in
the working source. Neither is reverted. Original cell positions are preserved.

- Cell 16: the original spectrum-animation glue figure is the first, default
  tab; a second tab loads the existing blackbody simulation's Sandbox and
  provides a direct relative link. The full-mode query exposes the vendor's
  native light/dark selector, controls and reset, without changing its source.
  The direct link permits full-page use on narrow screens. The cavity animation
  and its caption remain unchanged.
- Cell 21: the existing ultraviolet-catastrophe figure stays in its original
  location. A direct link to the same simulation's mode counter supplies a
  frequency-domain classical/quantum comparison, explicitly distinguished from
  the figure's per-wavelength spectrum.
- Cell 23: the original zinc stopping-potential figure is the default tab;
  the new activity is the second tab. Direct relative links work against the
  rebuilt book's own assets rather than an older hosted version. Existing
  photoelectric Manim animation is untouched.
- New asset: `_static/photoelectric-effect.html` is self-contained (local HTML,
  CSS and JavaScript, no remote dependencies). The activity uses native labeled
  controls, a keyboard-operable reset, live text readouts, a responsive graph
  with a text description, light/dark/automatic theme selection and a same-origin
  iframe-height adjustment. Standalone mode also works. The reset restores
  physical controls, not the student's theme preference.

## Existing blackbody asset audit

The distributed third-party asset is Blackbody Radiation v1.3 by Dr. David
Meier (Glidepath Science), CC BY-NC-SA 4.0. Its original credit/license,
internal navigation, full source and all Chapter 1 integration remain
unchanged. SHA-256:
`87b06cad4300718d3a721df676d130a0d18259743513e93cdb4e9bd422d15188`.
The course-book integration includes author attribution. No third-party
derivative was produced or license altered.

The actual shipped function definitions were executed independently in Node:
Planck spectral exitance per wavelength and frequency, radiance/exitance
conversion, Jacobian conversion, numerical integration over wavelength at
300, 3000, 5000, 5772 and 10000 K, sigma, inverse-temperature peak, T^4 power,
Rayleigh–Jeans long-wavelength convergence and unbounded classical
short-wavelength prediction, Wien approximation at short wavelength, and
classical frequency-domain limit. All checks passed. The reused app is a broad
simulation rather than a new reduced custom app; initial view is focused on the
Sandbox, and existing theme and reset controls are retained.

## Photoelectric model

Inputs: five representative work functions matching chapter values where
available (zinc 4.30 eV; sodium 2.36 eV; lithium 2.93 eV; tungsten 4.63 eV;
silver 4.64 eV), 150–700 nm wavelength, 0–10 W/m² irradiance, and −8 to +4 V
collector voltage relative to the emitter. The work functions are illustrative
rather than universal properties of all surfaces.

The photon energy is hc/lambda, threshold wavelength hc/phi, and maximum
kinetic energy hf−phi when strictly above threshold; the physical stopping
potential magnitude is Kmax/e and the stopping collector voltage is negative.
At or below threshold, the idealized model reports zero current and no
measurable stopping potential, rather than reporting a negative kinetic
energy. The dashed extension of the graph is explicitly identified as
mathematical extrapolation only. Zero irradiance gives zero current, while
the above-threshold stopping potential remains a theoretical prediction.

The current model assumes a 1 cm² illuminated area, constant 1% external quantum
efficiency strictly above threshold, a uniform distribution of longitudinal
kinetic energy from zero to Kmax, and no space-charge or dark-current effects.
The saturation current is e times photon arrival rate times quantum efficiency;
the collected fraction is clamped to [0,1] and linearly decreases with negative
collector voltage until the stopping voltage. It is explicitly labeled
illustrative, not an experimental fit. Increasing irradiance at fixed wavelength
changes the current but not Kmax; changing wavelength at fixed irradiance also
changes the photon arrival rate. Tests cover threshold, work-function dependence,
all-zero illumination, intensity independence of stopping potential, flux scaling,
saturation, partial collection, cutoff, reset defaults and input guards.

## Validation and outstanding gates

- All original 51 cells retained; only Markdown cells 16, 21 and 23 modified,
  with every original line in its original order, all original figure directives
  and captions exact, and the worked solutions within these cells intact.
  Remaining 48 cells and notebook-level metadata exact, including 22 executable
  cells and stored outputs, both assignment cells, historical sources and
  other media. No static figure, poster, Manim video, or other chapter changed.
- `node tools/test_interactives.js` passed using actual model source; also parsed
  new inline scripts and checked accessible labels, reset and asset references.
- `python tools/test_release_notes.py`: 6 tests passed.
- `python tools/check_book.py`: 17 active pages, zero errors; expected 11 Chapter 3
  video references. Version and notes extraction passed. Workflow YAML parsed.
- Added CI gates for model and release-note checks, and local HTTP Chromium smoke
  checks on the built asset and actual Chapter 3 tab-sets at desktop/mobile
  sizes. The smoke test exercises threshold, keyboard reset, intensity,
  collector voltage, themes, blackbody focused view and mode navigation,
  plus visibility of rendered figures' interactive tabs and direct links.
  Deployment/publication conditions themselves are unchanged.
- Local Chromium launch failed: Playwright headless shell absent, system Chromium
  wrapper has no browser binary. Jupyter Book is not installed locally either.
  Browser smoke test was syntax-checked but not executed successfully; visual
  appearance, responsive behavior, MyST/Sphinx tab rendering, and hosted browser
  acceptance remain pending. CI installs Playwright and Chromium before its
  browser gate; that installation and the gate must be verified on GitHub.
- No deployment, tag, GitHub Release or agentic handoff initiated.
