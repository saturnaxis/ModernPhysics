"""Extract original scene cells into a new offline rendering workspace."""
import ast
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ("SpectrometerApparatus.png", "BlackbodyCavityBackground.png", "XRayTubeBackground.png", "XRayTargetCloseup.png")

def extract(target):
    notebook = json.loads((ROOT / "Manim/Experimental_Quantum_manim.ipynb").read_text())
    scripts = {}
    for cell in notebook["cells"]:
        source = "".join(cell["source"])
        if source.startswith("%%writefile "):
            header, body = source.split("\n", 1)
            name = header.split()[1]
            if Path(name).name != name or not name.endswith(".py") or name in scripts:
                raise ValueError(name)
            ast.parse(body)
            scripts[name] = body
    if len(scripts) != 9:
        raise ValueError("Expected nine scene modules")
    target.mkdir(parents=True, exist_ok=False)
    for name, body in scripts.items():
        (target / name).write_bytes(body.encode("utf-8"))
    for name in ASSETS:
        shutil.copyfile(ROOT / "Chapter_3" / name, target / name)

if __name__ == "__main__":
    extract(Path(sys.argv[1]))
