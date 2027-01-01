"""Build with the accepted Chapter 3 PNG protected from notebook-side writes."""
from functools import wraps
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from validated_artifact import digest, git, require, require_clean

ROOT = Path(__file__).resolve().parents[1]
ASSET = Path('Chapter_3/Ulrey1918_Tungsten_Bremsstrahlung.png')
ACCEPTED_SHA = '9db4be3e641bf43114649c9268cc93a8fa307a5908b9911f1c478601911aa0ed'
REPORT = Path('_build/protected-asset-isolation.json')


def install_redirect(protected, generated):
    """Kernel-only redirect; leave the Figure, glue output and all other saves alone."""
    from matplotlib.figure import Figure
    original = Figure.savefig
    protected = Path(protected).resolve()
    generated = Path(generated)

    @wraps(original)
    def savefig(self, fname, *args, **kwargs):
        if isinstance(fname, (str, bytes, os.PathLike)):
            if Path(os.fsdecode(fname)).resolve() == protected:
                fname = generated
        return original(self, fname, *args, **kwargs)

    Figure.savefig = savefig


def kernel_environment(root, scratch):
    """Use a private IPython startup profile, inherited by notebook kernels."""
    require(not scratch.resolve().is_relative_to(root.resolve()), 'scratch must be outside checkout')
    profile = scratch/'ipython'
    startup = profile/'profile_default/startup'
    startup.mkdir(parents=True)
    generated = scratch/ASSET.name
    (startup/'00_modernphysics_isolation.py').write_text(
        f'import sys\nsys.path.insert(0, {str(ROOT/"tools")!r})\n'
        f'try:\n    from build_book_isolated import install_redirect\nfinally:\n    sys.path.pop(0)\n'
        f'install_redirect({str(root/ASSET)!r}, {str(generated)!r})\n',
        encoding='utf-8')
    return dict(os.environ, IPYTHONDIR=str(profile)), generated


def build(root=ROOT):
    report = root/REPORT
    report.parent.mkdir(exist_ok=True)
    report.unlink(missing_ok=True)
    evidence = {'asset': ASSET.as_posix(), 'accepted_sha256': ACCEPTED_SHA,
                'success': False}
    asset = root/ASSET
    try:
        require_clean(root)
        evidence.update(commit=git(root, 'rev-parse', 'HEAD'),
                        tree=git(root, 'rev-parse', 'HEAD^{tree}'))
        evidence['before_sha256'] = digest(asset)
        require(evidence['before_sha256'] == ACCEPTED_SHA, 'accepted PNG differs before build')
        with tempfile.TemporaryDirectory(prefix='modernphysics-build-', dir=os.environ.get('RUNNER_TEMP')) as tmp:
            env, generated = kernel_environment(root, Path(tmp))
            result = subprocess.run(['jupyter-book', 'build', '.', '--all'], cwd=root, env=env)
            evidence['build_exit_code'] = result.returncode
            if asset.is_file():
                evidence['after_sha256'] = digest(asset)
            require_clean(root)
            require(evidence['after_sha256'] == ACCEPTED_SHA, 'accepted PNG differs after build')
            require(result.returncode == 0, f'book build exited {result.returncode}')
            require(generated.is_file(), 'expected notebook PNG redirect was not exercised')
            with generated.open('rb') as stream:
                require(stream.read(8) == b'\x89PNG\r\n\x1a\n', 'redirected output is not a PNG')
            evidence['generated_sha256'] = digest(generated)
            evidence['generated_bytes'] = generated.stat().st_size
            evidence['success'] = True
    except Exception as exc:
        evidence['error'] = str(exc)
        raise
    finally:
        report.write_text(json.dumps(evidence, indent=2, sort_keys=True)+'\n', encoding='utf-8')
        print(json.dumps(evidence, sort_keys=True), flush=True)


if __name__ == '__main__':
    try:
        build()
    except Exception as exc:
        print(f'Protected asset build isolation failed: {exc}', file=sys.stderr)
        sys.exit(1)
