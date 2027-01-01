"""Non-promoting focused validation; select explicit manifest indices."""
import argparse
import re
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import time

import run_preflight as preflight
import run_browser_suites as browser

ROOT = preflight.ROOT
SELECTION = ROOT / 'tools/focused_selection.json'
KEYS = ('scientific', 'rendered', 'browser')
# Exact commands audited as standalone; unknown commands conservatively build.
# Dependencies: scientific manifest indices, in addition to full source checks.
STANDALONE = {
    ('tools/test_rutherford_detector_interactive_browser.py',): (18,),
    ('tools/test_rutherford_detector_toggle_browser.py',): (18, 19),
    ('tools/test_moseley_interactive_browser.py',): (7, 8),
    ('tools/test_moseley_interactive_math_browser.py',): (7, 8, 9),
    ('tools/test_thomson_video_candidate.py', '--browser'): (13, 14),
    ('tools/test_rutherford_viewport_browser.py',): (2, 17, 20),
    ('tools/test_rutherford_viewport_browser.py', '--typography'): (2, 17, 21),
    ('tools/test_rutherford_viewport_browser.py', '--lineweight'): (2, 17, 22),
}
# Pin dependency identities so a manifest reorder cannot silently substitute tests.
DEPENDENCIES = {
    2: ('python', 'tools/test_rutherford_model.py'),
    7: ('python', 'tools/test_moseley_graph.py'),
    8: ('python', 'tools/test_moseley_interactive.py'),
    9: ('python', 'tools/test_moseley_interactive_math.py'),
    13: ('python', 'tools/test_thomson_video_candidate.py'),
    14: ('python', 'tools/check_thomson_video.py'),
    17: ('python', 'tools/test_rutherford_interactive.py'),
    18: ('python', 'tools/test_rutherford_detector_interactive.py'),
    19: ('python', 'tools/test_rutherford_detector_toggle.py'),
    **dict(zip(range(20, 24), preflight.AUDITED)),
}


# Only audited chapter-local paths qualify. Unknown paths, deletions and shared
# infrastructure conservatively select the entire inventory.
CHAPTER4_LOCAL = {
    'Chapter_4/structure-of-the-atom.ipynb',
    '_static/rutherford-interactive.html',
    '_static/rutherford-detector-interactive.html',
    '_static/moseley-interactive.html',
}
RELEASE_METADATA = {
    'tools/focused_selection.json', 'VERSION', 'Design/CHANGELOG.md', 'Design/CHAPTER04_DEVELOPMENT_MAP.md',
    'Design/CHAPTER04_MEDIA_DEVELOPMENT_PLAN_v1.3.07.md',
}

# Exact audited paths only; unknown, deleted and shared presentation paths
# retain the comprehensive fallback. Historical candidate suites remain available.
PRESENTATION = {
    '_static/rutherford-interactive.html': (4, 17),
    '_static/rutherford-detector-interactive.html': (5, 6),
    '_static/moseley-interactive.html': (12, 13),
}
NON_PRESENTATION = RELEASE_METADATA - {'tools/focused_selection.json'} | {
    'Design/DESIGN_PRINCIPLES.md',
    'Design/CHAPTER04_EVIDENCE_v1.3.07.06.06.03.01.md',
    'tools/chapter_evidence.py', 'tools/chapter_receipts.py',
    'tools/test_chapter_evidence.py', 'tools/test_chapter_receipts.py',
}
# Focused-only exact figure dependencies. All source/science/rendered gates remain.
FIGURE_DEPENDENCIES = {
    "Chapter_4/F03-alpha-scattering.svg": [
        4,
        17,
        18,
        19
    ],
    "Chapter_4/F04-impact-parameter.svg": [
        4,
        17,
        18,
        19
    ],
    "Chapter_4/F05-differential-scattering.svg": [
        7
    ],
    "Chapter_4/F06-bohr-energy-levels.svg": [
        8
    ],
    "Chapter_4/F06-bohr-orbital-radii.svg": [
        8
    ],
    "Chapter_4/F07-hydrogen-balmer-spectrum.svg": [
        9
    ],
    "Chapter_4/F07-hydrogen-transitions-v1.3.06.07.01.svg": [
        9
    ],
    "Chapter_4/F08-xray-transitions.svg": [
        10
    ],
    "Chapter_4/F08-xray-vacancy.svg": [
        10
    ],
    "Chapter_4/F09-moseley-experimental.svg": [
        11,
        12,
        13
    ],
    "Chapter_4/F10-franck-hertz-apparatus.svg": [
        14
    ],
    "Chapter_4/F11-franck-hertz-curve3.svg": [
        14
    ]
}
FOCUSED_BROWSER_INVENTORY = [
    [
        "tools/test_interactive_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_code_wrap_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_contents_layout.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_rutherford_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_rutherford_detector_interactive_browser.py"
    ],
    [
        "tools/test_rutherford_detector_toggle_browser.py"
    ],
    [
        "tools/test_f05_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f06_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f07_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f08_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_f09_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_moseley_interactive_browser.py"
    ],
    [
        "tools/test_moseley_interactive_math_browser.py"
    ],
    [
        "tools/test_f10_f11_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_thomson_video_candidate.py",
        "--browser"
    ],
    [
        "tools/test_thomson_video_browser.py",
        "--html",
        "_build/html"
    ],
    [
        "tools/test_rutherford_viewport_browser.py"
    ],
    [
        "tools/test_rutherford_viewport_browser.py",
        "--typography"
    ],
    [
        "tools/test_rutherford_viewport_browser.py",
        "--lineweight"
    ],
    [
        "tools/test_reading_browser.py",
        "--html",
        "_build/html"
    ]
]

def chapter_selection(paths, manifests, inventory, *, focused_local=False):
    paths = set(paths)
    prose = {path for path in paths if path.startswith('PROSE:')}
    # Pin the selected commands against the existing audited manifest.
    expected = {
        4: ['tools/test_rutherford_browser.py', '--html', '_build/html'],
        5: ['tools/test_rutherford_detector_interactive_browser.py'],
        6: ['tools/test_rutherford_detector_toggle_browser.py'],
        12: ['tools/test_moseley_interactive_browser.py'],
        13: ['tools/test_moseley_interactive_math_browser.py'],
        17: ['tools/test_rutherford_viewport_browser.py'],
    }
    if len(inventory) != 20 or any(inventory[i-1] != cmd for i, cmd in expected.items()):
        raise ValueError('Browser inventory changed; re-audit required')
    all_science = list(range(1, len(manifests['scientific']) + 1))
    all_rendered = list(range(1, len(manifests['rendered']) + 1))
    if prose and paths <= NON_PRESENTATION | prose:
        return {'scientific': all_science, 'rendered': all_rendered, 'browser': []}, 'routine'
    if paths and paths <= NON_PRESENTATION:
        return {'scientific': all_science, 'rendered': [], 'browser': []}, 'routine'
    if paths and paths <= NON_PRESENTATION | PRESENTATION.keys() and paths & PRESENTATION.keys():
        suites = sorted({i for path in paths & PRESENTATION.keys() for i in PRESENTATION[path]})
        if len(suites) <= 3:
            return {'scientific': all_science, 'rendered': all_rendered, 'browser': suites}, 'presentation'
    if focused_local and paths & FIGURE_DEPENDENCIES.keys() and paths <= NON_PRESENTATION | FIGURE_DEPENDENCIES.keys() | PRESENTATION.keys():
        if inventory != FOCUSED_BROWSER_INVENTORY:
            raise ValueError('Focused figure browser inventory changed; re-audit required')
        suites = {2, 3, 20}
        for path in paths:
            suites.update(FIGURE_DEPENDENCIES.get(path, PRESENTATION.get(path, ())))
        return {'scientific': all_science, 'rendered': all_rendered, 'browser': sorted(suites)}, 'presentation'
    return {'scientific': all_science, 'rendered': all_rendered,
            'browser': list(range(1, len(inventory) + 1))}, 'comprehensive'

def plain_notebook_edit(base, path):
    # Only ordinary markdown paragraph edits qualify; any structural, code,
    # metadata, directive, math, link or output change is presentation-sensitive.
    try:
        before = json.loads(subprocess.check_output(['git','show',base+':'+path], cwd=ROOT))
        after = json.loads((ROOT/path).read_text())
        if len(before['cells']) != len(after['cells']):
            return False
        for old, new in zip(before['cells'], after['cells']):
            if old == new:
                continue
            if old.get('cell_type') != 'markdown' or new.get('cell_type') != 'markdown':
                return False
            for cell in (old, new):
                source = cell.pop('source')
                if not re.fullmatch(r'[A-Za-z0-9 .,;!?\n\r\t]+', ''.join(source)):
                    return False
            if old != new:
                return False
        return before == after
    except (ValueError, KeyError, TypeError, OSError, subprocess.CalledProcessError):
        return False


def changed_paths(base):
    if len(base) != 40 or any(c not in '0123456789abcdef' for c in base):
        raise ValueError('automatic base must be a full lowercase commit SHA')
    subprocess.check_call(['git', 'merge-base', '--is-ancestor', base, 'HEAD'], cwd=ROOT)
    raw = subprocess.check_output(['git', 'diff', '--no-renames', '--name-status', '-z', base, 'HEAD'], cwd=ROOT)
    fields = raw.decode('utf-8').split('\0')
    if fields.pop() != '' or len(fields) % 2:
        raise ValueError('invalid git diff inventory')
    # A deletion or type change must not be treated as an ordinary local edit.
    return [('PROSE:' + path if status == 'M' and re.fullmatch(r'Chapter_(?:[1-9]|1[0-2])/[^/]+\.ipynb', path) and plain_notebook_edit(base, path) else path)
            if status in ('A', 'M') else 'UNCLASSIFIED:' + path
            for status, path in zip(fields[::2], fields[1::2])]

def select(raw, inventory):
    if isinstance(raw, str):
        raw = [] if not raw else [int(x) for x in raw.split(',')]
    if not isinstance(raw, list) or any(type(i) is not int for i in raw):
        raise ValueError('selection must contain integer manifest indices')
    if len(raw) != len(set(raw)) or any(i < 1 or i > len(inventory) for i in raw):
        raise ValueError('invalid or duplicate manifest index')
    return [inventory[i-1] for i in sorted(raw)]


def unique_object(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError('duplicate selection key: ' + key)
        result[key] = value
    return result


def selection_file(path):
    raw = path.read_bytes()
    data = json.loads(raw, object_pairs_hook=unique_object)
    if isinstance(data, dict) and set(data) == {'auto_base'} and isinstance(data['auto_base'], str):
        return data, hashlib.sha256(raw).hexdigest()
    if not isinstance(data, dict) or set(data) != set(KEYS):
        raise ValueError('selection file requires exactly scientific, rendered, browser arrays')
    if any(not isinstance(data[k], list) for k in KEYS):
        raise ValueError('selection values must be arrays')
    return data, hashlib.sha256(raw).hexdigest()


def plan(scientific, rendered, browsers, manifests, browser_inventory):
    s = select(scientific, manifests['scientific'])
    r = select(rendered, manifests['rendered'])
    b = select(browsers, browser_inventory)
    if not (s or r or b):
        raise ValueError('select at least one suite')
    integrated = any(tuple(c) not in STANDALONE for c in b)
    if r or integrated:
        s = manifests['scientific']
    else:
        for c in b:
            for i in STANDALONE[tuple(c)]:
                command = manifests['scientific'][i-1]
                if tuple(command) != DEPENDENCIES[i]:
                    raise ValueError('standalone dependency manifest changed; re-audit required')
                s.append(command)
    if integrated:
        r = manifests['rendered']
    if any(tuple(c) in preflight.AUDITED for c in s):
        s = [c for c in manifests['scientific'] if c in s or tuple(c) in preflight.AUDITED]
    s = [c for c in manifests['scientific'] if c in s]
    return {'source': manifests['source'], 'scientific': s,
            'rendered': r, 'browser': b, 'build': bool(r or integrated)}


def guard(env, from_file):
    if env.get('GITHUB_ACTIONS') != 'true':
        return
    event, ref = env.get('GITHUB_EVENT_NAME'), env.get('GITHUB_REF', '')
    if event == 'push' and (ref == 'refs/heads/development' or ref.startswith('refs/heads/development/focused/')) and from_file:
        return
    if event == 'workflow_dispatch' and (ref == 'refs/heads/development' or ref.startswith('refs/heads/development/')) and not from_file:
        return
    raise ValueError('focused validation requires development dispatch or focused-branch manifest push')


def provenance(root):
    def git(*args):
        return subprocess.check_output(['git', *args], cwd=root, text=True).strip()
    status = git('status', '--porcelain=v1', '--untracked-files=all')
    return {'commit': git('rev-parse', 'HEAD'), 'tree': git('rev-parse', 'HEAD^{tree}'),
            'clean': not status, 'working_tree_status': status}


def new_output():
    # Always external to checkout, preventing generated reports entering the book.
    parent = os.environ.get('RUNNER_TEMP') if os.environ.get('GITHUB_ACTIONS') == 'true' else None
    return Path(tempfile.mkdtemp(prefix='modernphysics-focused-', dir=parent))


def execute(selected, output, workers, inventory, stage):
    def run_preflight(name, commands, **kwargs):
        def task():
            # Keep command inventory unchanged; retain reports from this invocation.
            report = ROOT / (name + '-check.json')
            before = report.stat().st_mtime_ns if report.exists() else None
            try:
                return preflight.run(commands, output/name, **kwargs)
            finally:
                if report.exists() and report.stat().st_mtime_ns != before:
                    (output/name).mkdir(exist_ok=True)
                    (output/name/report.name).write_bytes(report.read_bytes())
        stage(name, task)

    run_preflight('source', selected['source'])
    if selected['scientific']:
        group = preflight.AUDITED if any(tuple(c) in preflight.AUDITED for c in selected['scientific']) else ()
        run_preflight('scientific', selected['scientific'], workers=workers, parallel_group=group)
    if selected['build']:
        def command(name, args):
            def run():
                with (output/(name + '.log')).open('w') as log:
                    return subprocess.run(args, cwd=ROOT, stdout=log, stderr=subprocess.STDOUT).returncode
            stage(name, run)
        # Clean generated output first so a removed source cannot leave stale pages.
        command('clean', ['jupyter-book', 'clean', '.', '--all'])
        try:
            command('build', [sys.executable, 'tools/build_book_isolated.py'])
        finally:
            report = ROOT/'_build/protected-asset-isolation.json'
            if report.exists():
                (output/report.name).write_bytes(report.read_bytes())
        command('thebe', [sys.executable, 'tools/clean_rendered_thebe.py', '--html',
                          '_build/html', '--report', str(output/'thebe-cleanup.json')])
        run_preflight('rendered', selected['rendered'])
    if selected['browser']:
        baseline = json.loads(browser.BASELINE.read_text())['browser']
        if [r['suite'] for r in baseline] != inventory:
            raise ValueError('browser inventory differs from baseline')
        stage('browser', lambda: browser.run(selected['browser'], output/'browser', workers=workers,
              estimates={tuple(r['suite']):r['seconds'] for r in baseline},
              timeout_overrides=browser.SUITE_TIMEOUTS))
        summary = output/'browser/summary.json'
        if summary.exists():
            for row in sorted(json.loads(summary.read_text()), key=lambda r: -r['seconds']):
                print(f"Browser timing: {row['seconds']:.2f}s worker={row['worker']} {' '.join(row['suite'])}", flush=True)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    for key in KEYS:
        p.add_argument('--' + key, default=None)
    p.add_argument('--selection-file', action='store_true', help='read tools/focused_selection.json')
    p.add_argument('--comprehensive', action='store_true', help='run all existing suites on development dispatch')
    p.add_argument('--workers', type=int, choices=(1, 2, 4), default=4)
    p.add_argument('--plan-only', action='store_true')
    args = p.parse_args(argv)
    output = new_output()
    report = {'mode': 'focused', 'promotion_eligible': False, 'success': False,
              'status': 'initializing', 'workers': args.workers, 'stages': []}
    def save():
        (output/'plan.json').write_text(json.dumps(report, indent=2)+'\n')
    def stage(name, fn):
        entry = {'name': name, 'status': 'running'}
        began = time.monotonic()
        report['stages'].append(entry)
        save()
        try:
            code = fn()
            entry['exit_code'] = code
            if code != 0:
                raise RuntimeError(f'{name} failed (exit {code})')
            entry['status'] = 'passed'
        except Exception:
            entry['status'] = 'failed'
            raise
        finally:
            entry['wall_seconds'] = round(time.monotonic() - began, 3)
            save()
    print(f'FOCUSED ONLY — NOT PROMOTION ELIGIBLE; diagnostics: {output}', flush=True)
    try:
        report.update(provenance(ROOT))
        guard(os.environ, args.selection_file)
        if os.environ.get('GITHUB_ACTIONS') == 'true':
            if not report['clean'] or report['commit'] != os.environ.get('GITHUB_SHA'):
                raise ValueError('hosted focused validation requires clean exact workflow SHA')
        if args.selection_file:
            if any(getattr(args, k) is not None for k in KEYS):
                raise ValueError('file and explicit selection are mutually exclusive')
            data, digest = selection_file(SELECTION)
            report['selection_sha256'] = digest
        else:
            data = {k: getattr(args, k) or '' for k in KEYS}
        report['requested'] = data
        manifests = json.loads((ROOT/'tools/preflight_suites.json').read_text())
        inventory = json.loads((ROOT/'tools/browser_suites.json').read_text())
        if args.comprehensive:
            if args.selection_file or any(getattr(args,k) is not None and getattr(args,k) != '' for k in KEYS):
                raise ValueError('comprehensive and explicit selection are mutually exclusive')
            data, scope = chapter_selection(['UNCLASSIFIED:requested'], manifests, inventory)
            report.update(auto_scope=scope, resolved_selection=data)
        if 'auto_base' in data:
            base = os.environ.get('MP_PUSH_BASE', data['auto_base'])
            if (os.environ.get('GITHUB_ACTIONS') == 'true'
                    and os.environ.get('GITHUB_EVENT_NAME') == 'push'
                    and os.environ.get('GITHUB_REF') in ('refs/heads/development', 'refs/heads/development/focused/preview-fast-track', 'refs/heads/development/focused/chapter04-validation', 'refs/heads/development/focused/live-preview-activation-review')):
                # Initial author-review artifact must exercise the entire existing inventory.
                paths = ['UNCLASSIFIED:preview-fast-track']
            else:
                try:
                    paths = changed_paths(base)
                except (ValueError, subprocess.CalledProcessError):
                    paths = ['UNCLASSIFIED:invalid-base']
            report['comparison_base'] = base
            data, scope = chapter_selection(paths, manifests, inventory, focused_local=True)
            report.update(auto_scope=scope, changed_paths=paths, resolved_selection=data)
        selected = plan(*(data[k] for k in KEYS), manifests, inventory)
        report['plan'] = selected
        report['status'] = 'planned' if args.plan_only else 'running'
        save()
        if args.plan_only:
            if os.environ.get('GITHUB_OUTPUT'):
                with open(os.environ['GITHUB_OUTPUT'], 'a') as file:
                    file.write('browser=' + str(bool(selected['browser'])).lower() + '\n')
            return 0
        execute(selected, output, args.workers, inventory, stage)
        report['final_provenance'] = provenance(ROOT)
        if os.environ.get('GITHUB_ACTIONS') == 'true' and (
                not report['final_provenance']['clean'] or report['final_provenance']['commit'] != report['commit']):
            raise ValueError('hosted working tree changed during validation')
        report.update(status='passed', success=True)
        return 0
    except Exception as exc:
        report.update(status='failed', error=str(exc))
        print(f'FOCUSED FAILURE: {exc}', file=sys.stderr, flush=True)
        return 1
    finally:
        save()
        print(json.dumps(report, indent=2), flush=True)


if __name__ == '__main__':
    sys.exit(main())
