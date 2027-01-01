"""Advisory exact-input evidence comparison; never grants permission to skip tests."""
import hashlib
import json
import os
from pathlib import Path
import subprocess


def git(root, *args):
    return subprocess.check_output(['git', *args], cwd=root)


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def tree(root):
    root = Path(root)
    if not root.is_dir() or root.is_symlink():
        raise ValueError('missing or linked input root')
    result = {}
    for path in sorted(root.rglob('*')):
        if path.is_symlink() or not (path.is_file() or path.is_dir()):
            raise ValueError('unsupported input: ' + str(path))
        if path.is_file():
            result[path.relative_to(root).as_posix()] = digest(path.read_bytes())
    if not result:
        raise ValueError('empty input inventory')
    return result


def fingerprint(root, rendered, environment):
    root, rendered = Path(root).resolve(), Path(rendered).resolve()
    if root == rendered or root in rendered.parents or rendered in root.parents:
        raise ValueError('rendered snapshot must be isolated')
    required = {'python', 'playwright', 'chromium', 'os_image', 'fonts', 'launch_config'}
    if set(environment) != required or any(not isinstance(v, str) or not v.strip() for v in environment.values()):
        raise ValueError('incomplete environment identity')
    def state():
        if git(root, 'status', '--porcelain', '--untracked-files=all', '--ignored'):
            raise ValueError('dirty or ignored checkout inputs')
        return git(root, 'rev-parse', 'HEAD').decode().strip()
    commit = state()
    tracked = git(root, 'ls-files', '-z').decode().split('\0')[:-1]
    if not tracked:
        raise ValueError('empty source inventory')
    source = {}
    for name in tracked:
        path = root / name
        if path.is_symlink() or not path.is_file():
            raise ValueError('unsupported tracked input')
        source[name] = digest(path.read_bytes())
    output = tree(rendered)
    if state() != commit or tree(rendered) != output:
        raise ValueError('inputs changed during capture')
    return {'schema': 1, 'commit': commit, 'source': source, 'rendered': output,
            'environment': dict(environment)}


def compare(previous, current):
    # Even matching evidence is untrusted until independently authenticated.
    match = previous == current and isinstance(current, dict) and current.get('schema') == 1
    return {'exact_match': match, 'advisory_only': True, 'publication_eligible': False,
            'required_invocations': 80, 'browser_required': 20}
