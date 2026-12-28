"""Guard existing visual assets against unintended edits; not visual acceptance."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'Design/CHAPTER04_RUTHERFORD_BASELINE.json').read_text())
errors = []
for name, expected in manifest['sha256'].items():
    path = ROOT / name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        errors.append(name)
if errors:
    raise SystemExit('Visual preservation baseline mismatch: ' + ', '.join(errors))
print(f"Chapter 4 Rutherford preservation: {len(manifest['sha256'])} assets passed")
