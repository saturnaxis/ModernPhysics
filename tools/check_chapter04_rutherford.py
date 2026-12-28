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
# Protect only the integrated figure blocks; unrelated notebook edits remain possible.
nb = json.loads((ROOT / 'Chapter_4/structure-of-the-atom.ipynb').read_text())
source = '\n'.join(''.join(c['source']) for c in nb['cells'])
import re
for label, expected in manifest.get('presentation_sha256', {}).items():
    pattern = (r'^```\{figure\} F03-alpha-scattering\.svg\n.*?^```$' if label == 'alpha-scattering-fig' else r'^``````\{etamu-tabbed-figure\}\n:name: impact-parameter-fig\n.*?^``````$')
    matches = re.findall(pattern, source, re.M | re.S)
    if len(matches) != 1 or hashlib.sha256(matches[0].encode()).hexdigest() != expected:
        errors.append(label)
if errors:
    raise SystemExit('Visual preservation baseline mismatch: ' + ', '.join(errors))
print(f"Chapter 4 Rutherford preservation: {len(manifest['sha256'])} assets passed")
