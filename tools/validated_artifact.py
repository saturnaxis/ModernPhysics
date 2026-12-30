"""Bind the full validated HTML tree to a single comprehensive Actions run.

This is integrity/provenance evidence, not a signature or promotion approval.
No cross-run, focused, or PR-to-main reuse is supported.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import shutil
import stat
import subprocess
import sys
import zipfile

ROOT = Path(__file__).resolve().parents[1]
COUNTS = {'source': 12, 'scientific': 35, 'rendered': 13, 'browser': 20}
PATH = '.github/workflows/pages.yml'
IDENTITY = ('GITHUB_REPOSITORY', 'GITHUB_RUN_ID', 'GITHUB_RUN_ATTEMPT', 'GITHUB_SHA',
            'GITHUB_REF', 'GITHUB_EVENT_NAME', 'GITHUB_WORKFLOW_REF', 'GITHUB_WORKFLOW_SHA')


def require(condition, message):
    if not condition:
        raise ValueError(message)


def read_json(path):
    def unique(pairs):
        result = {}
        for key, value in pairs:
            require(key not in result, f'duplicate JSON key: {key}')
            result[key] = value
        return result
    return json.loads(path.read_text(encoding='utf-8'), object_pairs_hook=unique)


def write_json(path, data):
    with path.open('x', encoding='utf-8') as out:
        json.dump(data, out, indent=2, sort_keys=True)
        out.write('\n')


def digest(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root, text=True).strip()


def require_clean(root):
    # NUL-delimited status preserves spaces, newlines and rename endpoints.
    status = subprocess.check_output(
        ['git', 'status', '--porcelain=v1', '-z', '--untracked-files=all'], cwd=root)
    require(not status, 'checkout is dirty: ' + json.dumps(
        [os.fsdecode(entry) for entry in status.split(b'\0') if entry]))


def identity(root, env):
    require(env.get('GITHUB_ACTIONS') == 'true' and env.get('GITHUB_JOB') == 'build',
            'only the comprehensive hosted build may produce or verify an artifact')
    require(all(env.get(k) for k in IDENTITY), 'missing workflow identity')
    result = {k: env[k] for k in IDENTITY}
    require(result['GITHUB_WORKFLOW_REF'].startswith(result['GITHUB_REPOSITORY'] + '/' + PATH + '@'),
            'wrong workflow')
    event, ref = result['GITHUB_EVENT_NAME'], result['GITHUB_REF']
    require(event in ('push', 'pull_request', 'workflow_dispatch'), 'unsupported event')
    if event == 'pull_request':
        require(env.get('GITHUB_BASE_REF') == 'main' and re.fullmatch(r'refs/pull/\d+/merge', ref),
                'expected main-targeted PR merge checkout')
    if event == 'push':
        require(ref == 'refs/heads/main', 'push outside main is not comprehensive')
    require(git(root, 'rev-parse', 'HEAD') == result['GITHUB_SHA'], 'checkout SHA mismatch')
    require_clean(root)
    result.update(tree=git(root, 'rev-parse', 'HEAD^{tree}'),
                  version=(root/'VERSION').read_text().strip(),
                  production_context=event != 'pull_request' and ref == 'refs/heads/main')
    return result


def safe_name(name):
    p = PurePosixPath(name)
    require(bool(p.parts) and not p.is_absolute() and p.as_posix() == name
            and all(x not in ('', '.', '..') for x in p.parts)
            and '\\' not in name and ':' not in name and '\x00' not in name,
            f'unsafe artifact path: {name!r}')
    return p


def inventory(html):
    require(html.is_dir() and not html.is_symlink(), 'HTML root missing or symlink')
    result = {}
    for p in sorted(html.rglob('*')):
        name = p.relative_to(html).as_posix()
        safe_name(name)
        mode = p.lstat().st_mode
        if stat.S_ISDIR(mode):
            continue
        require(stat.S_ISREG(mode), f'non-regular HTML entry: {name}')
        result[name] = {'size': p.stat().st_size, 'sha256': digest(p)}
    require('home.html' in result and 'version.json' in result, 'missing site entry points')
    return result


def evidence(root):
    manifests = read_json(root/'tools/preflight_suites.json')
    manifests['browser'] = read_json(root/'tools/browser_suites.json')
    require(set(manifests) == set(COUNTS), 'incorrect comprehensive stages')
    records = {}
    for stage, count in COUNTS.items():
        commands = manifests[stage]
        require(len(commands) == count, f'{stage} manifest changed')
        if stage == 'browser' and os.environ.get('MP_PRODUCTION_BASE'):
            import run_browser_suites
            commands = run_browser_suites.applicable_suites()
            count = len(commands)
        folder = root/('browser-diagnostics' if stage == 'browser' else 'preflight-diagnostics/'+stage)
        summary, metrics = read_json(folder/'summary.json'), read_json(folder/'metrics.json')
        require(len(commands) == count and len(summary) == count, f'{stage} incomplete inventory')
        require(metrics['success'] is True and metrics['expected'] == metrics['executed'] == count,
                f'{stage} failed or incomplete')
        require(metrics['workers'] == (2 if stage in ('scientific', 'browser') else 1),
                f'{stage} worker policy mismatch')
        key = 'suite' if stage == 'browser' else 'command'
        for i, (row, command) in enumerate(zip(summary, commands), 1):
            require(row['index'] == i and row[key] == command and type(row['exit_code']) is int
                    and row['exit_code'] == 0, f'{stage} invocation {i} mismatch/failure')
            if stage == 'browser':
                timeout = 600 if command == ['tools/test_interactive_browser.py', '--html', '_build/html'] else 180
                require(row['timeout_seconds'] == timeout
                        and metrics['suite_timeout_seconds'][str(i)] == timeout,
                        f'browser invocation {i} timeout mismatch')
        records[stage] = {'summary': summary, 'metrics': metrics}
    return records


def capture(root, env, path):
    write_json(path, identity(root, env))


def seal(root, env, initial, snapshot, bundle):
    current = identity(root, env)
    require(read_json(initial) == current, 'source or run identity changed')
    files = inventory(root/'_build/html')
    require(files == read_json(snapshot), 'HTML changed after rendered validation')
    require(read_json(root/'_build/html/version.json')['version'] == current['version'],
            'rendered version mismatch')
    validations = evidence(root)
    bundle.mkdir()
    archive = bundle/'html.zip'
    with zipfile.ZipFile(archive, 'x', compression=zipfile.ZIP_DEFLATED, compresslevel=3) as z:
        for name in files:
            z.write(root/'_build/html'/name, name)
    receipt = {'schema': 1, 'mode': 'comprehensive', 'identity': current,
               'source_manifest_sha256': digest(root/'tools/preflight_suites.json'),
               'browser_manifest_sha256': digest(root/'tools/browser_suites.json'),
               'archive_sha256': digest(archive), 'files': files, 'validation': validations}
    write_json(bundle/'receipt.json', receipt)
    return digest(bundle/'receipt.json')


def verify(root, env, initial, bundle, target, expected_digest):
    receipt_path = bundle/'receipt.json'
    require(re.fullmatch(r'[0-9a-f]{64}', expected_digest or '') is not None
            and digest(receipt_path) == expected_digest, 'receipt digest mismatch')
    receipt = read_json(receipt_path)
    current = identity(root, env)
    require(receipt['schema'] == 1 and receipt['mode'] == 'comprehensive', 'not comprehensive evidence')
    require(receipt['identity'] == read_json(initial) == current, 'artifact source/run mismatch')
    require(receipt['source_manifest_sha256'] == digest(root/'tools/preflight_suites.json')
            and receipt['browser_manifest_sha256'] == digest(root/'tools/browser_suites.json'),
            'manifest mismatch')
    require(receipt['validation'] == evidence(root), 'validation evidence mismatch')
    archive = bundle/'html.zip'
    require(digest(archive) == receipt['archive_sha256'], 'archive digest mismatch')
    files = receipt['files']
    require(files == inventory(root/'_build/html'), 'artifact differs from validated HTML')
    target.mkdir()
    try:
        with zipfile.ZipFile(archive) as z:
            require(len(z.infolist()) == len(files) and set(z.namelist()) == set(files),
                    'archive inventory mismatch (extra, missing or duplicate entries)')
            for entry in z.infolist():
                name = safe_name(entry.filename)
                require(stat.S_ISREG(entry.external_attr >> 16) and not entry.is_dir(),
                        'non-regular archive entry')
                expected = files[entry.filename]
                require(entry.file_size == expected['size'], 'archive size mismatch')
                dest = target.joinpath(*name.parts)
                dest.parent.mkdir(parents=True, exist_ok=True)
                with z.open(entry) as src, dest.open('xb') as dst:
                    shutil.copyfileobj(src, dst)
                require(digest(dest) == expected['sha256'], 'extracted file digest mismatch')
        require(inventory(target) == files, 'extracted site inventory mismatch')
        require(read_json(target/'version.json')['version'] == current['version'],
                'extracted version mismatch')
    except Exception:
        shutil.rmtree(target)
        raise
    return {'mode': 'comprehensive', 'commit': current['GITHUB_SHA'], 'tree': current['tree'],
            'run': current['GITHUB_RUN_ID'], 'attempt': current['GITHUB_RUN_ATTEMPT'],
            'production_context': current['production_context'],
            'files': len(files), 'bytes': sum(f['size'] for f in files.values()),
            'mandatory_invocations': sum(len(v['summary']) for v in receipt['validation'].values()), 'receipt_sha256': expected_digest}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage', choices=('capture', 'snapshot', 'seal', 'verify'))
    args = parser.parse_args()
    env = os.environ
    temp = Path(env['RUNNER_TEMP'])
    initial = temp/'modernphysics-source.json'
    snapshot = temp/'modernphysics-html-snapshot.json'
    if args.stage == 'capture':
        capture(ROOT, env, initial)
    elif args.stage == 'snapshot':
        require(identity(ROOT, env) == read_json(initial), 'source or run identity changed')
        write_json(snapshot, inventory(ROOT/'_build/html'))
    elif args.stage == 'seal':
        sha = seal(ROOT, env, initial, snapshot, temp/'modernphysics-validated')
        with open(env['GITHUB_OUTPUT'], 'a') as output:
            print(f'receipt_sha256={sha}', file=output)
        print('Validated comprehensive receipt SHA-256:', sha)
    else:
        report = verify(ROOT, env, initial, temp/'modernphysics-downloaded',
                        temp/'modernphysics-verified-html', env['EXPECTED_RECEIPT_SHA'])
        print(json.dumps(report, indent=2))


if __name__ == '__main__':
    try:
        main()
    except Exception as exc:
        print(f'Exact-source artifact validation failed: {exc}', file=sys.stderr)
        sys.exit(1)
