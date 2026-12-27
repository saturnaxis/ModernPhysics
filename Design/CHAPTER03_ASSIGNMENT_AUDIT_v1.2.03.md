# Chapter 3 assignment audit — v1.2.03

**Release summary:** Organize Chapter 3 into three in-class exercises and eight homework problems, with clarified assumptions and consistent submission formatting.

## Baseline and scope

Verified the exact v1.2.02 changed-files archive against the working source.
Chapter 3 is scheduled for three meetings per the development map. The proposed
allocation below gives each meeting one coherent problem, progresses from
classical charged-particle dynamics to photon energy and relativistic scattering,
and leaves all remaining original questions for homework. Actual class pacing
and author acceptance remain to be confirmed; no syllabus or other chapter was
edited. The original 50th cell is replaced by two Markdown cells using Chapter
2's assignment structure (not its stale Chpt01 filenames). The current PHYS 321
homework template governs the filename and copying instructions.

## Original-to-new question mapping and solvability

| Original homework | New location | Topic and review |
|---|---|---|
| 1 | In-Class 1 (meeting 1) | Crossed fields. Wording clarifies an electron moving undeflected and requests one valid vector arrangement. Given speed and electric field determine the magnetic-field magnitude; force cancellation is attainable for perpendicular fields. |
| 2 | Homework 1 | Millikan force diagrams. Replace ambiguous “falling freely” with falling downward through air, specify rising through air, and identify frictional force as air drag. Gravity, buoyancy, drag and electrical forces can be identified independently of terminal-speed assumptions; the droplet's charge sign is not required to depict the direction of the electric force that makes it rise in the oil-drop model. |
| 3 | Homework 2 | Lyman and Balmer series limits. Both follow from the limiting Rydberg relation; no extra data are needed beyond the chapter's constant. |
| 4 | Homework 3 | Four Wien-law estimates. Kelvin temperatures are supplied and cover a broad range of spectral peaks; all four values retained. |
| 5 | Homework 4 | Stefan–Boltzmann estimates. Explicit unit-emissivity (blackbody) approximation and emitted rather than net flux remove the missing-emissivity and ambient-temperature ambiguity. Both Celsius temperatures retained; conversion to kelvin required. |
| 6 | In-Class 2 (meeting 2) | Silver photoelectric threshold and kinetic energy. Clarify that the halved wavelength is half the threshold wavelength. Given work function suffices for both parts; reinforces the inverse wavelength–energy relationship. |
| 7 | Homework 5 | Tungsten photoelectric threshold. Given limiting wavelength and required maximum kinetic energy determine the incident frequency; no independent work-function lookup is required. |
| 8 | Homework 6 | Dental X-ray cutoff. Correct capitalization and wording; given acceleration voltage suffices under the chapter's Duane–Hunt approximation. |
| 9 | In-Class 3 (meeting 3) | Compton energy transfer. Specify maximum *kinetic* energy rather than ambiguous energy; initially stationary free electron and given photon energy define the relativistic kinematics. |
| 10 | Homework 7 | Recoil-corrected pair-production threshold. Clarify initially stationary nucleus and unchanged rest mass after recoil; the symbolic invariant-mass proof is well-posed. Retain the original target expression and numerical factors. |
| 11 | Homework 8 | Electron and proton pair-production targets. Clarify that the initially stationary target remains in the final state with unchanged rest mass. Both cases can be solved using the threshold invariant and the appropriate tabulated rest masses. |

Independent numbering starts at Problem 1 in each section. All 11 original
prompts, numerical inputs and multipart labels appear exactly once; no new
questions or public answers were introduced. The worked examples are unchanged.
The selected class questions are intentionally short enough to allow collaborative
reasoning, calculation and discussion within a 50-minute meeting. Homework
covers Millikan, spectral limits, thermal radiation, photoelectric effect,
X-ray cutoff, and pair production. Pair-production problems 10 and 11 are
related but not duplicates: the first is a general proof and the second applies
the threshold to two targets with different masses.

## Integrated validation and acceptance

- Exact v1.2.02 archive comparison: all six archive entries matched working source
  bytes before the edit.
- Notebook: valid JSON, nbformat 4.2; 51 cells (previously 50). First 49 cells and
  notebook-level metadata exactly equal as JSON objects to the baseline.
  All 11 worked examples, code cells, outputs, figure blocks, videos and historical
  references in those cells remain unmodified. No media or other chapters edited.
- Assignment checks: 3 + 8 numbered admonitions, sequential labels, distinct
  question bodies, all original IDs represented once, unchanged numeric tokens
  in corresponding prompts, original multipart labels, balanced directive fences
  and inline math delimiters, bold blockquoted text, two guidelines links and
  two Colab tips, two matching Chpt03 filename pairs. No solution directives.
- Scientific review: independent local calculations/limiting-case checks for
  original problems 1 and 3–10 and both target cases of 11; qualitative direction
  review for problem 2. All checks passed; numerical answers are excluded from
  the release. The proof in problem 10 and the target cases in problem 11 are
  consistent with conservation of four-momentum.
- Routine source validator: `python tools/check_book.py --report ...` passed
  17 active pages, 0 source errors; 11 expected Chapter 3 videos. Release notes
  extraction passed. No executable notebook cells changed; repeat execution of
  v1.2.02's 22 Chapter 3 code cells was not necessary for this Markdown-only patch.
- Jupyter Book, MyST parser and nbformat packages are not installed locally.
  Clean hosted build, rendered math, admonitions, link/Colab launch, responsive
  presentation and author review are pending. No deployment, GitHub release,
  tag, or agentic handoff initiated.
