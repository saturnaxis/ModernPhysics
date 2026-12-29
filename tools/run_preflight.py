"""Shared strict sequential preflight with per-command timings and logs."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]


def run(commands, output, timeout=300):
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for index, command in enumerate(commands, 1):
        args = list(command)
        env = os.environ.copy()
        if args[0] == 'MPLBACKEND=Agg':
            env['MPLBACKEND'] = 'Agg'
            args.pop(0)
        if args[0] == 'python':
            args[0] = sys.executable
        log = output / f'{index:02d}-{Path(args[1]).stem}.log'
        start = time.monotonic()
        try:
            with log.open('w') as stream:
                code = subprocess.run(args, cwd=ROOT, env=env, stdout=stream,
                                      stderr=subprocess.STDOUT, timeout=timeout).returncode
        except subprocess.TimeoutExpired:
            code = 124
        except OSError as exc:
            code = 125
            with log.open('a') as stream:
                stream.write(str(exc))
        elapsed = round(time.monotonic() - start, 2)
        print(f'{command}: exit={code}, seconds={elapsed}', flush=True)
        print(log.read_text(errors='replace'), flush=True)
        results.append({'command': command, 'exit_code': code, 'seconds': elapsed, 'log': log.name})
        (output / 'summary.json').write_text(json.dumps(results, indent=2) + '\n')
        if code:
            return 1
    return 0 if results else 1


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=['source', 'scientific', 'rendered'])
    args = parser.parse_args()
    commands = json.loads((ROOT / 'tools/preflight_suites.json').read_text())[args.stage]
    return run(commands, ROOT / 'preflight-diagnostics' / args.stage)


if __name__ == '__main__':
    sys.exit(main())
