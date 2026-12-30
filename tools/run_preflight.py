"""Strict preflight; only audited Rutherford viewport commands may overlap."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
AUDITED = tuple(('node', 'tools/test_rutherford_viewport.js', *flags)
                for flags in ((), ('--typography',), ('--lineweight',), ('--integrated',)))


def run(commands, output, timeout=300, workers=1, parallel_group=()):
    if workers not in (1, 2, 4) or timeout <= 0:
        raise ValueError('invalid workers or timeout')
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    start = time.monotonic()
    results = []
    group = tuple(map(tuple, parallel_group))
    indexed = list(enumerate(commands, 1))
    matches = [i for i, c in indexed if tuple(c) in group]
    if group and (len(matches) != len(group) or len(set(group)) != len(group)
                  or matches != list(range(matches[0], matches[0]+len(group)))
                  or tuple(tuple(commands[i-1]) for i in matches) != group):
        raise ValueError('audited group must occur exactly once, contiguous and ordered')

    def execute(index, command):
        args = list(command)
        env = os.environ.copy()
        if args[0] == 'MPLBACKEND=Agg':
            env['MPLBACKEND'] = 'Agg'
            args.pop(0)
        if args[0] == 'python':
            args[0] = sys.executable
        name = f'{index:02d}-{Path(args[1]).stem}'
        log = output / (name + '.log')
        scratch = output / name / 'tmp'
        scratch.mkdir(parents=True, exist_ok=True)
        env.update(TMPDIR=str(scratch), TEMP=str(scratch), TMP=str(scratch))
        began = time.monotonic()
        code = 125
        try:
            with log.open('w') as stream:
                proc = subprocess.Popen(args, cwd=ROOT, env=env, stdout=stream,
                    stderr=subprocess.STDOUT, start_new_session=(os.name == 'posix'))
                try:
                    code = proc.wait(timeout=timeout)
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
                    stream.write(f'\nCommand timed out after {timeout} seconds\n')
        except OSError as exc:
            with log.open('a') as stream:
                stream.write(str(exc))
        return {'index': index, 'command': command, 'exit_code': code,
                'seconds': round(time.monotonic()-began, 2), 'log': log.name,
                'start_offset_seconds': round(began-start, 3), 'diagnostics': name}

    def record(batch):
        results.extend(batch)
        for r in batch:
            print(f"{r['command']}: exit={r['exit_code']}, seconds={r['seconds']}", flush=True)
            print((output/r['log']).read_text(errors='replace'), flush=True)
        (output/'summary.json').write_text(json.dumps(results, indent=2)+'\n')

    group_wall = 0.0
    i = 0
    while i < len(indexed):
        if matches and i+1 == matches[0]:
            began = time.monotonic()
            batch = indexed[i:i+len(group)]
            with ThreadPoolExecutor(max_workers=workers) as pool:
                futures = [pool.submit(execute, *task) for task in batch]
                records = [f.result() for f in futures]
            group_wall = time.monotonic()-began
            i += len(batch)
        else:
            records = [execute(*indexed[i])]
            i += 1
        record(records)
        if any(r['exit_code'] for r in records):
            break
    success = bool(results) and [r['index'] for r in results] == list(range(1, len(commands)+1)) and all(r['exit_code']==0 for r in results)
    metrics = {'workers': workers, 'wall_seconds': round(time.monotonic()-start, 2),
               'cumulative_seconds': round(sum(r['seconds'] for r in results), 2),
               'parallel_group_wall_seconds': round(group_wall, 2),
               'parallel_group_cumulative_seconds': round(sum(r['seconds'] for r in results if r['index'] in matches), 2),
               'expected': len(commands), 'executed': len(results), 'success': success}
    (output/'summary.json').write_text(json.dumps(results, indent=2)+'\n')
    (output/'metrics.json').write_text(json.dumps(metrics, indent=2)+'\n')
    print(json.dumps(metrics), flush=True)
    return 0 if success else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['source', 'scientific', 'rendered'])
    parser.add_argument('--workers', type=int, choices=(1, 2), default=2)
    args = parser.parse_args()
    commands = json.loads((ROOT/'tools/preflight_suites.json').read_text())[args.stage]
    scientific = args.stage == 'scientific'
    return run(commands, ROOT/'preflight-diagnostics'/args.stage,
               workers=args.workers if scientific else 1,
               parallel_group=AUDITED if scientific else ())


if __name__ == '__main__':
    sys.exit(main())
