"""Lossless presentation split of the protected composite; no data refitting."""
from pathlib import Path
from PIL import Image
root = Path(__file__).resolve().parents[2] / "Chapter_3"
with Image.open(root / "compton_two_panel_dark.png") as im:
    assert im.size == (3366, 1496)
    for name, box in [("apparatus", (55,45,1670,1300)), ("data", (1710,45,3315,1410))]:
        im.crop(box).save(root / f"compton_{name}_panel.png")
