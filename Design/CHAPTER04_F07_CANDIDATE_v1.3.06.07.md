# F07 Hydrogen spectra — v1.3.06.07

Date: 2026-12-28. Base: v1.3.06.06.01. Candidate-only release; no visual acceptance of new artwork claimed. Existing hosted force-execution and browser verification requirements remain active.

## Source and instructional scope

The existing hydrogen-spectrum-fig in cell 13 (one-based) uses hydrogen_spectrum.gif (HyperPhysics, http://hyperphysics.phy-astr.gsu.edu/hbase/hyde.html), containing a schematic and a small experimental spectrum inset. Its caption describes hydrogen discharge/5000 V, 600 lines/mm grating and display color limitations. Preserve the entire existing image and caption in the notebook during this release; no attempt to recreate or extract an experimental photograph, and no new source/license claim about the original. New original Matplotlib artwork is theoretical, not measured data, under repository license.

Use the accepted Chapter 3 interactive's existing reduced-mass hydrogen model R_H = 1.096776 × 10⁷ m⁻¹, λ_vacuum = 1/[R_H(1/n² − 1/k²)], k>n. This is the hydrogen vacuum value, not Chapter 4's infinite-nuclear-mass R∞ or the original illustration's conventional air wavelengths; the small difference is explicitly a model/medium distinction, not a correction of the existing chapter or its historical figure. No new scientific exposition added in the notebook. Existing spectral series interactive remains byte-identical and can optionally be linked on integration, without a duplicate interactive.

## Candidate A — Calculated hydrogen Balmer spectrum

Linear vacuum wavelength axis, 400–700 nm, consistent with the Chapter 3 visible-band convention. Four first visible examples: Hα (3→2) 656.5 nm, Hβ (4→2) 486.3 nm, Hγ (5→2) 434.2 nm, Hδ (6→2) 410.3 nm. The next line (7→2) is below this defined band. Both emission and schematic absorption line locations are mathematically identical; absorption requires initial n=2 population, not a prediction that cold ground-state hydrogen absorbs Balmer photons. The representative continuum uses an illustrative wavelength color interpolation, rather than a measured spectral density or calibrated display color. Dark absorption strokes and emission colors compared against their actual backgrounds; contrast at each stroke ≥3:1. Equal line heights and widths explicitly convey no experimental intensity or broadening. Distinct labels and leader lines preserve wavelength positions.

## Candidate B — Hydrogen emission transitions

Common horizontal level lines n=1…6, with selected Lyman 2–4→1, Balmer 3–6→2, and Paschen 4–6→3 downward open arrows. All finite transitions terminate at the correct lower level. UV/IR examples use neutral arrows; Balmer visible arrows match Candidate A colors and labels. Absorption reverses the arrows. Level spacing is explicitly schematic, not proportional to energy differences; the adjacent accepted F06 energy-level panel already shows the calibrated energy axis. Do not infer relative photon energies from the lengths in this schematic. All selected Lyman examples fall in ultraviolet, Paschen in infrared, Balmer examples in the visible convention.

## Reproduction and proposed presentation

Run `python tools/generate_hydrogen_spectra.py` (Matplotlib 3.10.8, deterministic SVG salt, no SVG date, PNG at 180 dpi). Original local SVG/PNG pairs: 1620 × 900 spectrum and 1620 × 1044 transitions. 16 pt base/labels, 14 pt ticks and notes, 2.5 pt spectral strokes and open arrows, 1.15 pt leaders and construction lines. The white figure backgrounds maintain a stable presentation in both book themes; reviewed 700 and 500 px previews. Actual native tab-fit, small-screen readability, light/dark and 120% zoom require integration review. No global design settings changed.

Proposed integration (subject to explicit author approval): one native hydrogen-spectrum-fig tab-set, Calculated spectrum first, Transitions second, and Original illustration third to retain the existing supplied visual evidence and experimental context. The original is not newly sourced or presented as our own artwork; preserve its existing credit. If an original-only display is preferred, retain the original image/credit and experimental caption separately as historical/reference context, not as a description of the calculated art. Proposed common caption: Calculated Balmer emission and absorption occur at the same vacuum wavelengths; the transitions shown terminate at the characteristic lower level for each series. Calculated figures: original ModernPhysics artwork. Original illustration: HyperPhysics (retain original link and exact experimental caption context, clearly scoped to that illustration). No changes to F06, figures, derivation or examples.

Proposed alts: (A) Four labeled calculated hydrogen Balmer emission lines and corresponding dark absorption lines on a shared linear 400–700 nm vacuum wavelength scale; colors and intensities illustrative. (B) Downward emission arrows from selected hydrogen levels to n=1, n=2 and n=3, grouped into Lyman, Balmer and Paschen series; Balmer arrow colors match the spectrum; level spacing schematic.

## Author acceptance criteria
1. Calibrated vacuum wavelengths, shared emission/absorption positions, and n=2 condition.
2. Accurate transition direction/endpoints, series grouping and appropriate schematic spacing.
3. Spectral colors, contrast, typography, annotation clearance and graphical balance.
4. Proposed complementary tab presentation, preservation of original experimental context and attribution.

New candidate registry is separate from the 93 previously accepted checks. Tests verify the Chapter 3 model constant and reduced-mass value, visible domain and convergence, actual plotted wavelength and arrow anchors, equal line weights, contrast, label bounds, SVG/PNG aspect ratios and unchanged notebook. Await author acceptance before any integration; no deployment.
