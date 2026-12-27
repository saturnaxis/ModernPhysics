# Chapter 3 visual audit — v1.2.06

Baseline v1.2.05.05, hosted run 141057225129, commit b7f2cf2. Supplied validation archive reports 17 active pages, zero rendered errors, 20 generated pages scanned, 19 changed and 74 obsolete scripts removed. Prior hosted acceptance covers physics and eight rendered tab checks. Colab launch link validation is not actual execution in Colab.

## Figure entries

| Figure | Evidence and disposition |
|---|---|
| Thomson realistic | Local PNG inspected. Field directions consistent; dense labels at phone width, historical inset source unverified. Caption no longer asserts photographic provenance. Retain asset. |
| Thomson schematic | Local PNG inspected. Electric force up, magnetic force down for rightward electrons; dashed path bends beyond plates. Caption states straight tangent outside field. Artwork correction requires author review. |
| Millikan apparatus | Local PNG inspected. Downward field and viewing microscope consistent with schematic suspension. Apparatus is illustrative, not a verified photograph. Retain. |
| Hydrogen emission/absorption | Local PNG inspected. Emission and absorption concept correct, but line positions and emission ticks are not quantitatively aligned (e.g. blue-green line near 500 rather than 486 nm). Caption flags schematic and directs to accurate wavelengths and interactive. Recommend figure-specific replacement. |
| Closed tube overtones | External OpenStax figure directive and source credit inspected; actual remote image not retrieved locally. Improved descriptive alt and responsive width. Node at closed end and antinode at open end are correct for displacement. Hosted visual check required. |
| Ultraviolet catastrophe | Local PNG inspected. Planck peak 579.6 nm at 5000 K, about 12.8 kW m^-2 sr^-1 nm^-1, consistent with plotted peak. Classical divergence qualitatively correct. No generator located; quantitative full-curve validation not possible. |
| Zinc stopping potential | Local PNG inspected. Threshold near 1.04e15 Hz for 4.3 eV, positive slope h/e. Graphic labels signed intercept as positive 4.3; caption explicitly corrects to -4.3 V and identifies markers as illustrative. Recommend figure-specific artwork correction. |
| Compton apparatus/spectra | Local PNG inspected. Synthetic points explicitly labeled; unshifted and shifted peaks at approximately expected positions for 45, 90, 135 degrees (shifts 0.00071, 0.00243, 0.00414 nm). Historical paper linked; not a digitization. Retain. |

## Animations

All eleven MP4s probed with ffprobe (1920x1080, 11.7–52.03 s); five sampled frames per video at 8, 30, 55, 80, 97 percent and matching posters visually inspected. This is a sampled audit, not exhaustive frame-by-frame review or verification of underlying numerical trajectories. No original Manim scene scripts found. All assets retained byte-for-byte. Native controls, posters and descriptive aria labels are present; captions provide textual context, but full transcript/audio-description and mobile legibility remain author review items. Dense small labels especially in Millikan, Doppler, photoelectric and Compton may require full-screen viewing.

| Animation | Sampled findings |
|---|---|
| ThomsonCRT | Field directions and balanced-speed formula consistent; final displacement relation assumes small deflection. |
| MillikanChargeData | Histogram and fit show 30 observations and 1.77e-19 C; 10.7% discrepancy explicitly acknowledged in caption. Full 100 observations unavailable. |
| SpectrometerMeasurement | Grating and monochrome plate sequence; four Balmer line positions qualitatively consistent. |
| SpectralDopplerShift | Reversed scale correctly reverses screen direction; 486.1 to 495.8 nm gives z approximately 0.020. |
| BlackbodyCavity | Absorption, equilibrium and emission sequence consistent; schematic rays. |
| BlackbodySpectrum | Equal wavelength bins explicitly mean spectral radiance, not photon counts; peaks shift correctly with temperature. |
| PhotoelectricEffect | Sodium 2.36 eV, 450 nm gives Kmax about 0.40 eV; negative collector cutoff distinct from positive stopping magnitude. Caption clarifies illustrative curves and fixed frequency. |
| XRayBremsstrahlung | 35 kV, 12 keV photon and 23 keV electron approximate balance; cutoff 0.0354 nm. Caption distinguishes schematic shape and neglected recoil. |
| ComptonScattering | 60 degree shift 1.21 pm and backscatter limit 4.85 pm correct. Small/low contrast text and early label near left edge warrant author review. |
| PairProduction | 2 MeV minus 1.022 MeV leaves 0.978 MeV including recoil. |
| PairAnnihilation | Opposite equal-energy photons in COM; 511 keV for negligible initial kinetic energy. |

## Computational figures

Cells 8, 9, 28 stored PNGs inspected and regenerated only for corrected axis terminology: charge magnitude, absolute charge, shifted energy. Data, binning, fit, markers and numerical outputs unchanged. Cell 28 uses five selected voltages from Millikan 1916 with assumed typo correction; original source link now points to committed PDF, and assumption and constant offset explicitly disclosed. Original table transcription not independently verified in this pass. Cell 39 Ulrey source executed with mocked glue in temporary directory; six cutoff, peak and area values visually checked against original Table III p. 408. Integrated areas proportional to table, peaks within grid spacing, 50 kV normalized maximum 10. Smooth curves not experimental samples; no change to source or committed PNG. Caption clarifies arbitrary normalization.

## Acceptance and provenance

Existing visual assets are preservation candidates, not assumed author-approved. Manifest protects seven local static figure PNGs, Ulrey PNG, 11 videos and 11 posters from accidental changes. No claim of original artwork authorship or licensing where not documented; historical inset and apparatus illustration provenance need author confirmation. No new visual assets or Manim renders. Existing external OpenStax attribution retained. Full hosted render, desktop/mobile visual review and actual Colab execution pending. Before milestone, request explicit decisions on hydrogen, zinc and Thomson artwork, remote OpenStax figure, and original Manim sources. No deployment or consolidation.
