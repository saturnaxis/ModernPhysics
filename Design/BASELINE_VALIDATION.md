# v1.2.01 validation record

Scope: candidate patch generated from supplied 2026-12-27 ModernPhysics snapshot
09b81068b6cfe47a035bce1bfeec5693413bc425. No push, deletion, release or
deployment performed.

Completed in scratch:
- Active source checker: 17 pages, zero errors.
- Rendered checker run against the **existing, supplied** docs output (not a new
  build): 17 active pages plus index, zero errors for scanned local media and
  expected videos. Chapter 3 has 11 expected videos and Chapter 2 has seven;
  both sets were found in existing HTML.
- Deliberate missing Compton MP4 fixture: checker correctly fails; file restored,
  source checker passed.
- YAML parse and assertions: correct push/main, PR/main, workflow_dispatch
  triggers, build → deploy → milestone graph, upload of _build/html only.
- Version/changelog validation and release notes extraction passed.
- Notebook structural comparison to supplied source: only source lines in
  Chapter 3 cells 9 and 10 changed. Stored output and metadata unchanged.
  Both local path layouts independently load the same 30 CSV records as before.
- Numerical/code-cell smoke execution across active notebooks in isolated temporary
  directories: zero Python exceptions in available local NumPy/SciPy/Matplotlib/
  IPython environment, with MyST glue mocked and Millikan remote CSV redirected
  to local data. This verifies neither notebook-kernel integration nor actual
  figures produced by the pinned dependency stack.
- No Manim assets, Chapter 1 or 2 content, or other notebook cells changed.
- No browser rendering/visual acceptance of the new output yet; no comprehensive
  internal link or scientific accuracy validation concluded.

Pending: clean hosted install and actual Jupyter Book/Sphinx build using proposed
requirements, notebook-kernel execution, new HTML media, warnings, visual and
mobile/dark/light comparison, live deployment and Pages settings. Jupyter Book
was not installed in the execution environment; no new full build was verified.
Review workflow logs before deleting docs. Strict notebook execution may reveal
previously ignored errors; fix rather than enabling blanket allow_errors.
