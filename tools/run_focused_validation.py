"""Non-promoting focused validation; select explicit manifest indices."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys

import run_preflight as preflight
import run_browser_suites as browser

ROOT = preflight.ROOT
OUTPUT = ROOT / 'focused-diagnostics'


def select(raw, inventory):
    if not raw:
        return []
    ids = [int(x) for x in raw.split(',')]
    if len(ids) != len(set(ids)) or any(i < 1 or i > len(inventory) for i in ids):
        raise ValueError('invalid or duplicate manifest index')
    return [inventory[i-1] for i in sorted(ids)]


def plan(scientific, rendered, browsers, manifests, browser_inventory):
    s = select(scientific, manifests['scientific'])
    r = select(rendered, manifests['rendered'])
    b = select(browsers, browser_inventory)
    if not (s or r or b):
        raise ValueError('select at least one suite')
    # Conservative prerequisites: full source, and full scientific/rendered
    # gates before any rendered/browser work. Never reuse a stale build.
    if r or b:
        s = manifests['scientific']
    if b:
        r = manifests['rendered']
    # The audited Rutherford group is indivisible.
    if any(tuple(c) in preflight.AUDITED for c in s):
        s = [c for c in manifests['scientific']
             if c in s or tuple(c) in preflight.AUDITED]
    return {'source': manifests['source'], 'scientific': s,
            'rendered': r, 'browser': b, 'build': bool(r or b)}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--scientific', default='')
    p.add_argument('--rendered', default='')
    p.add_argument('--browser', default='')
    p.add_argument('--workers', type=int, choices=(1, 2), default=2)
    p.add_argument('--plan-only', action='store_true')
    args = p.parse_args()
    manifests = json.loads((ROOT/'tools/preflight_suites.json').read_text())
    inventory = json.loads((ROOT/'tools/browser_suites.json').read_text())
    selected = plan(args.scientific, args.rendered, args.browser, manifests, inventory)
    if os.environ.get('GITHUB_ACTIONS') == 'true' and (
            os.environ.get('GITHUB_EVENT_NAME') != 'workflow_dispatch'
            or not os.environ.get('GITHUB_REF', '').startswith('refs/heads/development/')):
        raise SystemExit('focused validation requires manual development branch dispatch')
    OUTPUT.mkdir(exist_ok=True)
    report = {'mode': 'focused', 'promotion_eligible': False,
              'commit': subprocess.check_output(['git','rev-parse','HEAD'], cwd=ROOT, text=True).strip(),
              'plan': selected, 'success': False}
    def save():
        (OUTPUT/'plan.json').write_text(json.dumps(report, indent=2)+'\n')
    save()
    print(json.dumps(report, indent=2), flush=True)
    if args.plan_only:
        return 0
    if preflight.run(selected['source'], OUTPUT/'source'):
        return 1
    if selected['scientific']:
        group = preflight.AUDITED if any(tuple(c) in preflight.AUDITED for c in selected['scientific']) else ()
        if preflight.run(selected['scientific'], OUTPUT/'scientific', workers=args.workers, parallel_group=group):
            return 1
    if selected['build']:
        with (OUTPUT/'build.log').open('w') as log:
            if subprocess.run(['jupyter-book','build','.','--all'], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode:
                return 1
        if subprocess.run([sys.executable,'tools/clean_rendered_thebe.py','--html','_build/html','--report','thebe-cleanup.json'], cwd=ROOT).returncode:
            return 1
        if preflight.run(selected['rendered'], OUTPUT/'rendered'):
            return 1
    if selected['browser']:
        baseline = json.loads(browser.BASELINE.read_text())['browser']
        if [r['suite'] for r in baseline] != inventory:
            raise ValueError('browser inventory differs from baseline')
        if browser.run(selected['browser'], OUTPUT/'browser', workers=args.workers,
                       estimates={tuple(r['suite']):r['seconds'] for r in baseline},
                       timeout_overrides=browser.SUITE_TIMEOUTS):
            return 1
    report['success'] = True
    save()
    return 0


if __name__ == '__main__':
    sys.exit(main())
