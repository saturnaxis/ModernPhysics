"""Verify parsed audit and exact rendered publication fragments."""
import json
import re
from pathlib import Path
import yaml
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "_ext"))
from etamu_reading_metadata import parsed_entry, render_metadata, load_revision_registry, EXAMPLE_BASELINE, chapter_paths

ROOT = Path(__file__).resolve().parents[1]
KEYS = {'conceptual', 'examples', 'checkpoints', 'assignments', 'reference', 'multimedia', 'example_count'}




def validate(root):
    toc = yaml.safe_load((root / '_toc.yml').read_text())
    paths = [c['file'] for p in toc['parts'] for c in p['chapters']]
    expected = set(chapter_paths(root))
    if len(expected) != 12 or {p.split('/')[0] for p in expected} != {f'Chapter_{i}' for i in range(1, 13)}:
        raise ValueError('Expected exactly twelve numbered chapters')
    report = json.loads((root / '_build/reading-parsed-audit.json').read_text())
    if report.get('publication_enabled') is not True or set(report['chapters']) != expected:
        raise ValueError('Publication must be enabled and audit scope exact')
    for path, entry in report['chapters'].items():
        if 'error' in entry or set(entry.get('comparison', {})) != KEYS:
            raise ValueError(f'Incomplete parsed audit: {path}')
        for key, values in entry['comparison'].items():
            s, p, d = (values[k] for k in ('source', 'parsed', 'delta'))
            if any(type(n) is not int for n in (s, p, d)) or min(s, p) < 0 or d != p-s:
                raise ValueError(f'Invalid comparison: {path}: {key}')
        expected_count = EXAMPLE_BASELINE[int(path.split('/')[0].split('_')[1])-1]
        if any(entry['comparison']['example_count'][k] != expected_count for k in ('source', 'parsed')):
            raise ValueError(f'Worked-example baseline mismatch: {path}: expected {expected_count}')
        evidence = entry.get('parsed_evidence')
        if not isinstance(evidence, list) or not evidence:
            raise ValueError(f'Missing semantic evidence: {path}')
        for key in KEYS - {'example_count'}:
            total = sum(row['words'] for row in evidence if row['category'] == key and row['reason'] == 'prose')
            if total != entry['comparison'][key]['parsed']:
                raise ValueError(f'Semantic evidence count mismatch: {path}: {key}')
    revisions = load_revision_registry(root, expected)
    for path in [p + '.ipynb' if p + '.ipynb' in expected else p for p in paths] + [toc['root']]:
        html = (root / '_build/html' / Path(path).with_suffix('.html')).read_text()
        markers = re.findall(r'class=["\'][^"\']*\betamu-reading-metadata\b', html)
        if path in expected:
            counts = {k: v['parsed'] for k, v in report['chapters'][path]['comparison'].items()}
            entry = parsed_entry(path, counts, revisions)
            if report['chapters'][path].get('estimate') != entry['estimate']:
                raise ValueError(f'Parsed estimate mismatch: {path}')
            if len(markers) != 1 or html.count(render_metadata(entry)) != 1:
                raise ValueError(f'Missing, duplicate or incorrect published metadata: {path}')
            if re.search(r'\bwords\s*\|\s*\d+\s*min read', html):
                raise ValueError(f'Duplicate native metadata: {path}')
        elif markers:
            raise ValueError(f'Unexpected published metadata: {path}')
    print('12 complete parsed comparisons and exact published fragments; excluded pages unchanged in scope.')


if __name__ == '__main__':
    validate(ROOT)
