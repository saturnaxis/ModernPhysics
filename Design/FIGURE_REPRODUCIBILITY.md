# Figure reproducibility — v1.3.06.08.01

Hosted run 141701975549: all 125 source protections passed; `test_bohr_layout.py` failed historical byte comparison. Hosted Matplotlib 3.11.2, Pillow 13.0.0, NumPy 1.26.4; local successful replay Matplotlib 3.10.8, Pillow 12.3.0, NumPy 2.3.5. SVG metadata and raster encoding can differ; the exact failing filename was not logged. No claim that version metadata is the sole cause.

Mandatory CI: `python tools/test_figure_reproducibility.py`. This invokes the protected historical scientific tests by name, checks F08 stored fingerprints, compares two fresh-process generations byte-for-byte, checks SVG canvas and PNG dimensions, and checks orbital graphical-region pixel identity between freshly generated layout and panel variants. All prior source fingerprint gates remain mandatory. Historical test scripts are unchanged because they themselves are protected. Other Chapter 4 figure tests compare stored hashes or scientific models, not regenerated historical bytes; no changes required.

Historical provenance only: the original Python 3.13.5 Linux x86_64 environment used the package versions recorded below. Do not install the vulnerable historical Pillow version. The maintained `requirements-figures.txt` uses patched Pillow; optional `--historical-exact` measures whether the maintained environment still matches historical bytes, and may fail without invalidating accepted assets. Local Agg/FreeType 2.6.1 replay passed for all ten SVG/PNG files. The lock records the successful local package versions; OS, font and binary library differences can still affect exact reproduction. This explicit replay is not a cross-platform deployment requirement. It fails rather than silently accepting differences. No accepted assets are regenerated in place.

Hosted full book and browser verification pending. F08 candidates remain unintegrated.

## Security update v1.3.06.08.04
Original environment (provenance only): matplotlib==3.10.8, numpy==2.3.5, pillow==12.3.0, contourpy==1.3.3, cycler==0.12.1, fonttools==4.63.0, kiwisolver==1.5.0, packaging==25.0, pyparsing==3.3.2, python-dateutil==2.9.0.post0, six==1.17.0.
