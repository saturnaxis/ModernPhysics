# Chapter 3 narrative worked-example review — v1.2.03.01

**Release summary:** Revise all 11 Chapter 3 worked solutions into connected, student-level scientific narratives that model the PHYS 321 homework expectations.

## Writing standard

The instructor wants examples to model the reasoning and presentation in
Physical Review D, Physical Review Letters and AAS journals at junior-student
level: motivation, justified physical assumptions, a coherent derivation,
interpretation of the result and a concrete check or limitation. The goal is
not to copy journal text, impose research-level abstraction, or increase prose
for its own sake. The current Chapter 2 solution headings remain instructional
scaffolding; ordinary homework is still permitted to use unheaded connected
paragraphs per the PHYS 321 homework template. The new permanent narrative
scientific exposition principle is recorded in DESIGN_PRINCIPLES.md.

## Individual review

Baseline: all five entries in the v1.2.03 changed-files ZIP matched the working
tree byte for byte before revision. Cell numbers remain those of the original
Chapter 3 notebook.

| Cell | Worked example | Narrative revision |
|---|---|---|
| 2 | Thomson experiment | Explain how two independent measurements identify speed and charge-to-mass ratio; connect transverse acceleration to deflection, clarify the negative sign, and compare with the accepted magnitude and low-speed assumption. |
| 13 | Hydrogen spectral series | Establish why the series limits suffice instead of enumerating every line; connect increasing upper quantum number, photon energy and the observational wavelength interval; interpret each series. |
| 16 | Furnace spectrum | Motivate the cavity approximation, absolute temperature scale and difference between visible glow and spectral peak. |
| 19 | Solar radiation | Connect remotely observed peak temperature, surface flux, luminosity and projected interception area; distinguish local and total power, compare with measured solar flux and discuss the approximation. |
| 21 | Wien from Planck | Explain the empirical-to-theoretical test, dimensionless substitution, stationary condition, finite positive root and wavelength-spectrum convention. |
| 25 | Classical sodium photoelectric estimate | Justify the simplified surface-layer model and estimate how the incident energy is divided among atoms; interpret the resulting delay relative to prompt emission and identify the model's limitations. |
| 31 | Lithium stopping potential | Link work function, excess photon energy and polarity of the retarding potential; explain the small kinetic energy near threshold. |
| 33 | Lithium frequency and wavelength | Connect the specified higher kinetic energy to the preceding example and explain the physical meaning of the required ultraviolet radiation. |
| 37 | X-ray cutoff | Motivate energy conservation as an explanation of the short-wavelength boundary; quantify the scale of the neglected work function and retain Ulrey's experimental comparison. |
| 44 | Compton scattering | Explain binding-energy limits, the free-electron approximation, why backscattering gives the maximum energy transfer and how recoil direction satisfies momentum conservation. |
| 47 | Pair-production impossibility | Frame the question as simultaneous energy and momentum conservation; connect the incompatible inequalities and the role of an additional recoiling body. |

## Integrated validation

- All 11 original problem prompts and all text outside their worked-solution
  bodies preserved exactly. All 37 existing displayed equations retain exact
  text and order, including nested pair-conservation labels. Inline equations
  and definitions were retained or expressed naturally in surrounding prose;
  no original input data or results intentionally changed. All original
  equation-reference and external-link targets remain present.
- All four instructional headings and existing dropdown directives/options
  retained. Balanced delimiter and section checks passed for revised solutions.
- Notebook-level metadata and all cells outside the 11 solution-bearing
  Markdown cells exactly match the v1.2.03 JSON objects, including 22 code cells,
  stored numerical and graphical results, other Markdown, and both assignment
  cells. The non-solution portions of the 11 modified cells are also exact.
  No figures, Manim files, historical papers, other chapters or deployment
  workflow changed.
- Routine book source validator: 17 active pages checked, zero errors; 11
  Chapter 3 video references retained. Version and release-note extraction
  passed. Existing code and displayed equations remain exact, so code was not
  re-executed for this prose-only revision. No public assignment solutions added.
- Clean hosted Jupyter Book rendering and visual acceptance of revised prose
  remain pending (Jupyter Book/MyST are not available locally).
  No deployment, tag, GitHub Release, or agentic handoff initiated.
