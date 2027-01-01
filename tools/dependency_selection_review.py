"""Local advisory report only; never execute or authorize reduced validation."""
import argparse
import json
from pathlib import Path
import dependency_selection as advisory
import run_focused_validation as focused


def review(base):
    before = focused.provenance(focused.ROOT)
    if not before['clean']:
        raise ValueError('clean checkout required')
    paths = focused.changed_paths(base)
    root = focused.ROOT / 'tools'
    selection, mode = advisory.propose(paths, (root/'preflight_suites.json').read_bytes(),
                                       (root/'browser_suites.json').read_bytes(), focused.chapter_selection)
    if focused.provenance(focused.ROOT) != before:
        raise ValueError('checkout changed during planning')
    return {'advisory_only': True, 'publication_eligible': False,
            'required_invocations': 80, 'base': base, 'provenance': before,
            'paths': sorted(paths), 'candidate': selection, 'mode': mode}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('base')
    print(json.dumps(review(parser.parse_args().base), indent=2))
