"""Guard existing visual assets against unintended edits; not visual acceptance."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
manifest = json.loads((ROOT / 'Design/CHAPTER04_RUTHERFORD_BASELINE.json').read_text())
parser = argparse.ArgumentParser()
parser.add_argument('--html', type=Path, help='Also verify the built active interactive bytes')
args = parser.parse_args()
errors = []
for name, expected in manifest['sha256'].items():
    path = ROOT / name
    if not path.is_file() or hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        errors.append(name)
# The versioned accepted candidate is the sole source of the active HTML.
active = '_static/rutherford-interactive.html'
accepted = manifest['interactive_accepted_source']
history = manifest['interactive_acceptance_history']
if (manifest['sha256'].get(active) != manifest['sha256'].get(accepted)
        or history[-1]['source'] != accepted
        or history[-1]['accepted_version'] != manifest['interactive_accepted_version']
        or history[-1]['integrated_version'] != manifest['interactive_integrated_version']):
    errors.append('active interactive acceptance chain')
for record in history:
    if manifest['sha256'].get(record['source']) != record['sha256'] or not (ROOT / record['record']).is_file():
        errors.append('historical acceptance: ' + record['accepted_version'])
if args.html is not None:
    rendered = args.html / active
    if not rendered.is_file() or hashlib.sha256(rendered.read_bytes()).hexdigest() != manifest['sha256'][active]:
        errors.append('rendered active interactive')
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
print(f"Chapter 4 Rutherford preservation: {len(manifest['sha256'])} assets + {len(manifest.get('presentation_sha256', {}))} presentation blocks passed")
if args.html is not None:
    print('Rendered Rutherford interactive is byte-identical to approved candidate.')
