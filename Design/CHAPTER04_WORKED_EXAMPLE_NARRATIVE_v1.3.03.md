# Chapter 4 worked example narrative revision — v1.3.03

Baseline: v1.3.00 full source + v1.3.01 incremental patch + the revised,
typo-only v1.3.02 patch (Library revision 1). The withdrawn scientific-edit
candidate is not used. The author authorized reorganizing the worked
examples according to the established prior-chapter style. The scientific
approval rule in DESIGN_PRINCIPLES.md remains mandatory.

## Scope and cell-specific record

Use the active Chapter 2/3 named Example Problem headings, four-backtick
etamu-exercise admonitions, original questions in bold blockquotes and
three-backtick Show worked solution dropdowns with the established color,
icon and CSS classes. Each solution uses Introduction, Methodology,
Results and Discussion, and Conclusion. The narrative connects the
existing reasoning to the question, without changing scientific content.

| Zero-based cell | Example | Narrative focus |
|---|---|---|
| 1 | Scattering of an alpha particle by an electron | Motivate the collision estimate, organize original conservation equations and angular estimate, relate result to the observations. |
| 3 | Fraction of backward-scattered alpha particles | Motivate cumulative fraction, identify gold density and use existing calculation, interpret the result. |
| 6 | Alpha-particle scattering per detector area | Motivate experimental comparison, specify the existing detector calculation, retain the original comparison. |
| 9 | Nonrelativistic treatment of the hydrogen atom | Motivate the speed criterion, retain radius approximation and numerical estimate, connect it to the criterion. |
| 13 | Wavelength limits of the Paschen series | Motivate endpoint comparison, retain original reciprocal reasoning and wavelength calculation. |
| 17 | Hydrogen isotope wavelengths | Motivate the mass comparison, retain the tabulated masses, equations, results and historical context. |
| 22 | Moseley's L-series wavelengths | Motivate comparison with the empirical frequency expression, retain existing effective-charge argument and general formula. |

The old numbered exercise label Moseley_ex is retained as a named MyST target
attached to the new example heading. Homework Problem 6 uses a normal ref to
that same target instead of a numref for a numbered sphinx-exercise directive.
This is the only assignment change; all question wording and inputs remain
otherwise unchanged. No homework reallocation or new solutions.

## Preservation

All original math spans (inline and display) and question statements in the
seven examples are identical. All original source links and equation
references remain. Outside the reformatted example blocks and single link
change, Chapter 4 Markdown is unchanged. All five Python cells and outputs
are byte-identical at the cell-data level. All eleven figure-md blocks,
media and other chapters remain unchanged.

Previously noted scientific issues, including inconsistent expressions in
some worked calculations, remain intentionally unmodified per author
instruction and are recorded in CHAPTER04_EDITORIAL_AUDIT_v1.3.02.md.
No scientific corrections or model changes were applied; the verification
below establishes preservation and structure, not scientific acceptance.

## Verification

The source comparison checks exact math spans and questions, seven heading/
admonition/dropdown structures, all four headings once per solution, original
links, target/reference correspondence, unchanged surroundings, all unchanged
cells/metadata/outputs and unchanged archive paths. Existing regression gates
are unchanged. Full Jupyter Book rendering, keyboard and hosted visual
validation remain pending because the book build dependencies are unavailable.
