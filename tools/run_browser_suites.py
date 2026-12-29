"""Run every required browser suite; any failure blocks publication."""
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]

def run(suites, output, timeout=180):
    output.mkdir(parents=True, exist_ok=True)
    results = []
    for index, args in enumerate(suites, 1):
        name = f"{index:02d}-{Path(args[0]).stem}"
        start = time.monotonic()
        log = output / (name + '.log')
        print(f"::group::{name} {' '.join(args)}", flush=True)
        try:
            with log.open('w') as stream:
                result = subprocess.run([sys.executable, *args], cwd=ROOT, stdout=stream,
                    stderr=subprocess.STDOUT, timeout=timeout, env={**os.environ, 'MP_BROWSER_DIAGNOSTICS': str(output.resolve())})
            code = result.returncode
        except subprocess.TimeoutExpired:
            code = 124
        except OSError as exc:
            code = 125
            with log.open('a') as stream:
                stream.write(str(exc))
        print(log.read_text(errors='replace'), flush=True)
        print('::endgroup::', flush=True)
        results.append({'suite': args, 'exit_code': code, 'seconds': round(time.monotonic()-start, 2), 'log': log.name})
        (output/'summary.json').write_text(json.dumps(results, indent=2)+'\n')
    print(json.dumps(results, indent=2), flush=True)
    return 0 if results and all(r['exit_code']==0 for r in results) else 1

if __name__ == '__main__':
    suites = json.loads((ROOT/'tools/browser_suites.json').read_text())
    sys.exit(run(suites, ROOT/'browser-diagnostics'))
