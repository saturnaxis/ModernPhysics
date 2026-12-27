# Chapter 3 Manim source audit — v1.2.06.01

Baseline v1.2.06; v1.2.05.05 hosted acceptance already recorded (run 141057225129). No new hosted run or visual acceptance claimed. Original notebook copied byte-for-byte; nine scene modules extracted and compiled in an isolated directory, eleven scene classes. No published media or instructional notebook modified.

## Scene findings (zero-based notebook cell indices)

| Scene | Cell | Source assessment and limitations |
|---|---:|---|
| ThomsonCRT | 3 | RK4 Lorentz force signs correct; fields zero outside plates; all original trajectory assertions passed (D=1.1228267 illustrative units). Final e/m expression is magnitude, not signed electron q/m; assumes uniform transverse E and nonrelativistic motion. No change required. |
| MillikanChargeData | 8 | All 30 embedded records match local CSV, including +140.8 V for record 20; historical transcription ambiguity remains. Magnitude grouping floor(abs(q)/2)+1 and origin fit reproduce 1.77392996e-19 C. Grouping is heuristic, not independent proof of quantization; preserve historical context. |
| SpectrometerMeasurement | 12 | First-order normal-incidence grating equation, 260 grooves/mm, nonlinear position calibration and four Balmer wavelengths consistent. Photo overlay depends on fixed pixel coordinates; verify alignment in rerender. |
| SpectralDopplerShift | 12 | z=±0.020 scales wavelengths; reversal flips plate and calibration together. No velocity inference; correct sign interpretation. Small text on mobile remains a visual review item. |
| BlackbodyCavity | 16 | Conceptual absorption, re-emission and escape; not ray-traced equilibrium simulation. Background and opening coordinates fixed; verify alignment on rerender. |
| BlackbodySpectrum | 19 | Planck and Rayleigh–Jeans radiance units conversion correct (1e-12 from W per metre to kW per nm); bin averages use trapezoid integration. All source numerical assertions passed. Bins are radiance not photon counts. |
| PhotoelectricEffect | 24 | Sodium 2.36 eV, signed retarding voltage, threshold and normalized current model; all source numerical assertions passed. Constant yield assumed; positive-voltage saturation asymptotic. No measured I-V claim. Below threshold zero returned by stopping_voltage is a sentinel, not a measurable stopping potential; consider explicit undefined label if displayed. |
| XRayBremsstrahlung | 29 | Relativistic momentum and softened attractive Coulomb force correct; prescribed 35→23 keV loss and 12 keV photon neglect recoil; cutoff 0.0354 nm. Continuum is illustrative, not a predictive spectrum. Solver uses scalar atol=1e-11 for mixed SI positions and momenta (momentum ~1e-22 kg m/s); max_step helps but error control is not dimensionally appropriate. Recommend scaled variables or component tolerances and convergence tests before claiming numerical trajectory accuracy. |
| ComptonScattering | 35 | 71 pm incident, 60 degrees gives 1.21315512 pm shift; momentum vector difference and recoil direction correct. Wavelength exaggeration explicitly disclosed. |
| PairProduction | 40 | 2.000 MeV budget 1.022 rest + 0.978 kinetic shared with nucleus correct to rounding. Drawn paths/recoil displacement not quantitative momentum vectors; finite target threshold exceeds 1.022 MeV. Recommend explicit schematic qualification. |
| PairAnnihilation | 40 | Opposite equal-energy photons in center-of-momentum frame; 511 keV each for negligible initial kinetic energy. Not a universal lab-frame or all-channel result. |

## Other source and presentation findings

Notebook also includes four static figure generation cells (22, 27, 33, 38). Cell 27 explicitly contains the previously identified zinc intercept typo (`-phi/e = 4.3`); preserve original source until figure-specific approval. Cell 33 writes to Figures/; cell 38 has stale docstring filenames compared with actual constants. Do not execute whole notebook in repository root. Background provenance remains incomplete; four existing inputs fingerprinted without copying them into the repo twice. Existing poster/frame review from v1.2.06 remains applicable; no fresh render or frame comparison performed.

## Verification

Original notebook byte equality; nine extracted modules compile; 11 scene classes; four background assets copied to isolated workspace. 35 preservation fingerprints passed; 17 active source pages passed; 6 release-note, 2 rendered-policy, 4 cleanup tests passed; all four JS physics models passed. Executed extracted pure numerical Thomson methods and BlackbodySpectrum/PhotoelectricEffect source assertions without importing Manim; compared Millikan records and fit. Other scene assessments are static source review, not execution. Manim unavailable locally; exact environment, render equivalence, hosted JupyterBook and browser validation pending. No scene changes authorized or performed.
