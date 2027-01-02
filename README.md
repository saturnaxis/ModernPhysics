# PHYS 321: Modern Physics

Course notes, worked examples, visualizations, and computational exercises for **PHYS 321: Modern Physics** at [East Texas A&M University](https://www.etamu.edu/), developed by **Billy Quarles**.

**[Read the online course notes](https://saturnaxis.github.io/ModernPhysics/home.html)**

## Purpose

This Jupyter Book supports the transition from introductory physics to advanced study of relativity, quantum mechanics, and their applications. It emphasizes the relationship between experimental evidence and physical models, the development of symbolic solutions, and the interpretation of results.

Students develop their Python skills alongside the course material. Jupyter notebooks combine written reasoning, mathematical notation, calculations, and figures so that a solution can be explained, checked, and extended. Computational activities encourage students to predict behavior, vary parameters, and evaluate whether the results agree with the underlying physics.

## Course organization

- **Introduction:** The origins of modern physics, special relativity, early quantum experiments, and atomic structure.
- **Quantum Mechanics:** Wave functions, quantum models, the hydrogen atom, atomic physics, and statistical physics.
- **Applications of Modern Physics:** Molecules and lasers, semiconductors, nuclei, and elementary particles.

The course schedule determines the assigned sections and pacing.

## Using the material

The [course home page](https://saturnaxis.github.io/ModernPhysics/home.html) explains learning goals, study habits, and homework expectations. Analytical and computational solutions follow the reasoning of scientific writing: **Introduction, Method, Results and Discussion, and Conclusion**, with explicit headings used when helpful. Short-answer questions require one coherent paragraph of approximately five complete sentences. See the [homework template](https://saturnaxis.github.io/ModernPhysics/Preamble/HW_template.html) for examples, sentence minimums, formatting, and submission requirements.

The preamble provides references that students can revisit as their skills develop:

- [Who are these notes for?](https://saturnaxis.github.io/ModernPhysics/Preamble/who-for.html)
- [Introduction to Python](https://saturnaxis.github.io/ModernPhysics/Preamble/Python-basics.html)
- [Introduction to Markdown](https://saturnaxis.github.io/ModernPhysics/Preamble/Markdown-basics.html)

Read the rendered book online or open notebook chapters in Google Colab through the launch menu where available. Save a personal copy to edit and run the examples, or download the notebook source from the rendered page. Binder and Thebe are disabled; no live Python kernel is required to read the book or use its JavaScript interactives. The syllabus and individual assignments provide course policies, deadlines, and submission requirements.

## Sources

The course draws on [OpenStax: University Physics, Volume 3](https://openstax.org/books/university-physics-volume-3/pages/preface) and [Modern Physics for Scientists and Engineers](https://www.google.com/books/edition/Modern_Physics_for_Scientists_and_Engine/pWAKAAAAQBAJ?hl=en) by Thornton and Rex (2012). Additional sources are credited in the relevant chapters and captions.

## Development and feedback

These notes are an evolving teaching resource. Corrections and suggestions are welcome; identify the chapter and section and describe the issue clearly. For code-related problems, include the relevant cell, error message, and steps needed to reproduce the behavior.

### Book deployment and releases

The source notebooks and static assets are maintained in this repository. GitHub
Actions builds and validates the book with Jupyter Book 1. Merging to main does
not change the published book.

- **Preview:** a push to `development` builds the book. After approval, it updates the [development preview](https://saturnaxis.github.io/ModernPhysics/preview/home.html) only.
- **Published book:** chapter milestones (such as 1.5.00) and corrections (such as 1.4.05) are tagged on main, requested manually and approved before they replace the published book.

Development versions do not create tags. The version and history are tracked in
[VERSION](VERSION) and [Design/CHANGELOG.md](Design/CHANGELOG.md). Manim rendering
is separate from the book build.

- [Development preview](Design/DEVELOPMENT_PREVIEW.md)
- [Publishing milestones and corrections](Design/MILESTONE_PUBLICATION.md)
- [Chapter 5 starting point](Design/CHAPTER05_HANDOFF.md) — next chapter
- [Chapter 4 development map](Design/CHAPTER04_DEVELOPMENT_MAP.md) — completed milestone
- [Chapter 3 development map](Design/CHAPTER03_DEVELOPMENT_MAP.md) — completed milestone
- [Baseline validation](Design/BASELINE_VALIDATION.md)
- [Design principles](Design/DESIGN_PRINCIPLES.md)
- [Deployment and cleanup history](Design/DEPLOYMENT_AND_CLEANUP.md)

## License

Original material by Billy Quarles is licensed under a [Creative Commons Attribution 4.0 International License][cc-by]. Third-party material retains its own license and attribution requirements; consult the credit accompanying each item before reusing it.

[![CC BY 4.0][cc-by-image]][cc-by]

[cc-by]: https://creativecommons.org/licenses/by/4.0/
[cc-by-image]: https://i.creativecommons.org/l/by/4.0/88x31.png
