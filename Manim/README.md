# Chapter 3 animation source

`Experimental_Quantum_manim.ipynb` is the unmodified author-supplied notebook, including its stored outputs. It is not part of the instructional book or normal build. Scene docstrings report Manim Community 0.22.1; the original setup cell installs unpinned packages, so the exact original environment is unknown. The requirements file is a proposed environment, not a verified lockfile. Record Python, package versions, OS, fonts and renderer after a successful render.

## Render in an isolated working directory

Use a disposable Python 3.11 environment or Colab. On Debian/Ubuntu install build-essential, pkg-config, python3-dev, libcairo2-dev, libpango1.0-dev, libffi-dev, ffmpeg, texlive-latex-base, texlive-latex-extra, texlive-fonts-recommended, dvisvgm and DejaVu Sans fonts. Install `pip install -r Manim/requirements.txt` from the repository root; if the stated Manim version is unavailable, stop and record the discrepancy rather than silently substituting a version.

From the repository root run `python Manim/extract_scenes.py /path/to/empty/render-work` (choose a new directory). This extracts only the nine writefile cells verbatim after their magic line and copies the four background assets from Chapter_3. Change to that directory. Run `manim -qh --fps 30 --resolution 1920,1080 --disable_caching --renderer=cairo FILE SCENE` for a video and the same command with `-s` for a final-frame PNG. Inspect the actual output paths printed by Manim. Do not copy generated media over published files without scene-specific authorization. The notebook also contains four static-figure generation cells; do not run all cells in the repository root. The original Colab setup and render commands remain intact for provenance.

## Scene inventory

- `thomson_crt.py`: `ThomsonCRT`
- `millikanchargedata.py`: `MillikanChargeData`
- `SpectrometerBalmerDoppler.py`: `SpectrometerMeasurement`, `SpectralDopplerShift`
- `BlackbodyCavity.py`: `BlackbodyCavity`
- `BlackbodySpectrum.py`: `BlackbodySpectrum`
- `PhotoelectricEffect.py`: `PhotoelectricEffect`
- `XRayBremsstrahlung.py`: `XRayBremsstrahlung`
- `comptonscattering.py`: `ComptonScattering`
- `pair_processes.py`: `PairProduction`, `PairAnnihilation`

Published media: `_static/videos/<Scene>.mp4` and `_static/images/<Scene>_final.png`. The supplied source has not been rerendered or proven byte-identical to these videos. The four background images are existing repository assets, not newly generated artwork. The Millikan observations are embedded in the source and compared with `Chapter_3/oil_drop.csv`.
