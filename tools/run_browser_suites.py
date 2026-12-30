"""Run every required browser suite; any failure blocks publication."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
from queue import Empty, Queue
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
BASELINE = ROOT / 'Design/CHAPTER04_HOSTED_BASELINE_v1.3.07.04.08.01.json'


CHAPTER3_SUITE = ('tools/test_interactive_browser.py', '--html', '_build/html')
BROWSER_TIMEOUT = 180
SUITE_TIMEOUTS = {CHAPTER3_SUITE: 600}


def run(suites, output, timeout=BROWSER_TIMEOUT, workers=1, estimates=None, timeout_overrides=None):
    if workers < 1 or timeout <= 0:
        raise ValueError('positive workers and timeout required')
    timeout_overrides = {} if timeout_overrides is None else timeout_overrides
    if any(value <= 0 for value in timeout_overrides.values()):
        raise ValueError('positive suite timeout required')
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    estimates = estimates or {}
    tasks = Queue()
    indexed = list(enumerate(suites, 1))
    if workers > 1:
        indexed.sort(key=lambda pair: (-estimates.get(tuple(pair[1]), 0), pair[0]))
    for task in indexed:
        tasks.put(task)
    start = time.monotonic()

    def worker(worker_id):
        records = []
        while True:
            try:
                index, args = tasks.get_nowait()
            except Empty:
                return records
            budget = timeout_overrides.get(tuple(args), timeout)
            name = f'{index:02d}-{Path(args[0]).stem}'
            log = output / (name + '.log')
            folder = output / name
            began = time.monotonic()
            code = 125
            try:
                folder.mkdir(exist_ok=True)
                scratch = folder / 'tmp'
                scratch.mkdir(exist_ok=True)
                env = {**os.environ, 'MP_BROWSER_DIAGNOSTICS': str(folder),
                       'TMPDIR': str(scratch), 'TEMP': str(scratch), 'TMP': str(scratch)}
                with log.open('w') as stream:
                    proc = subprocess.Popen([sys.executable, *args], cwd=ROOT,
                        stdout=stream, stderr=subprocess.STDOUT, env=env,
                        start_new_session=(os.name == 'posix'))
                    try:
                        code = proc.wait(timeout=budget)
                    except subprocess.TimeoutExpired:
                        if os.name == 'posix':
                            try:
                                os.killpg(proc.pid, signal.SIGKILL)
                            except ProcessLookupError:
                                pass
                        else:
                            proc.kill()
                        proc.wait()
                        code = 124
                        stream.write(f'\nSuite timed out after {budget} seconds\n')
            except OSError as exc:
                with log.open('a') as stream:
                    stream.write(str(exc))
            records.append({'index': index, 'suite': args, 'exit_code': code,
                'seconds': round(time.monotonic()-began, 2), 'timeout_seconds': budget, 'log': log.name,
                'diagnostics': folder.name, 'worker': worker_id,
                'start_offset_seconds': round(began-start, 3)})

    with ThreadPoolExecutor(max_workers=workers) as pool:
        futures = [pool.submit(worker, i) for i in range(1, workers+1)]
        results = sorted([r for f in futures for r in f.result()], key=lambda r:r['index'])
    elapsed = time.monotonic()-start
    complete = [r['index'] for r in results] == list(range(1,len(suites)+1))
    success = bool(results) and complete and all(r['exit_code']==0 for r in results)
    totals = {str(i):sum(r['seconds'] for r in results if r['worker']==i) for i in range(1,workers+1)}
    metrics = {'workers': workers, 'wall_seconds': round(elapsed,2),
        'cumulative_seconds': round(sum(totals.values()),2), 'worker_seconds': totals,
        'worker_utilization': {k:round(v/elapsed,3) if elapsed else 0 for k,v in totals.items()},
        'default_timeout_seconds': timeout,
        'suite_timeout_seconds': {str(r['index']): r['timeout_seconds'] for r in results},
        'expected':len(suites),'executed':len(results),'success':success}
    (output/'summary.json').write_text(json.dumps(results,indent=2)+'\n')
    (output/'metrics.json').write_text(json.dumps(metrics,indent=2)+'\n')
    for r in results:
        print(f"::group::{r['log']} {' '.join(r['suite'])}",flush=True)
        print((output/r['log']).read_text(errors='replace'),flush=True)
        print('::endgroup::',flush=True)
    print(json.dumps(metrics,indent=2),flush=True)
    return 0 if success else 1


def applicable_suites():
    # Production always builds and runs all non-browser gates. Only browser
    # selection changes; shared smoke checks run on every production build.
    import run_focused_validation as focused
    inventory = json.loads((ROOT/'tools/browser_suites.json').read_text())
    manifests = json.loads((ROOT/'tools/preflight_suites.json').read_text())
    base = os.environ.get('MP_PRODUCTION_BASE', '')
    if not base:
        return inventory
    try:
        paths = focused.changed_paths(base)
    except (ValueError, subprocess.CalledProcessError):
        return inventory
    selection, scope = focused.chapter_selection(paths, manifests, inventory)
    if scope == 'comprehensive':
        return inventory
    return [cmd for i, cmd in enumerate(inventory, 1)
            if i in {2, 3, 20} | set(selection['browser'])]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workers',type=int,choices=(1,2),default=2)
    args=parser.parse_args()
    suites=json.loads((ROOT/'tools/browser_suites.json').read_text())
    baseline=json.loads(BASELINE.read_text())['browser']
    if [r['suite'] for r in baseline] != suites:
        raise ValueError('mandatory browser inventory differs from hosted baseline')
    return run(applicable_suites(), ROOT/'browser-diagnostics', workers=args.workers,
               estimates={tuple(r['suite']):r['seconds'] for r in baseline},
               timeout_overrides=SUITE_TIMEOUTS)

if __name__ == '__main__':
    sys.exit(main())
