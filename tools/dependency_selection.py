"""Nondeploying extension of focused selection; never authorizes publication."""
import hashlib
import json

PINS = {'preflight': '180a9ee6c04d1b527acfd3596962bb22ada401f1',
        'browser': '22709e407bf0252fe005c4050bd8371036d4f5b0'}
COMMON = {2, 3, 20}
LOCAL = {'_static/rutherford-interactive.html': {4, 17, 18, 19},
         '_static/rutherford-detector-interactive.html': {4, 5, 6},
         '_static/moseley-interactive.html': {11, 12, 13}}


def blob_id(raw):
    return hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()


def propose(changes, preflight_raw, browser_raw, existing):
    """Use existing planner; only narrow browser candidates for audited edits.

    Output is advisory until rendered dependency equivalence is established.
    """
    manifests = json.loads(preflight_raw)
    inventory = json.loads(browser_raw)
    if (blob_id(preflight_raw) != PINS['preflight'] or
            blob_id(browser_raw) != PINS['browser']):
        raise ValueError('manifest identity changed; comprehensive re-audit required')
    paths = set(changes)
    full = {'scientific': list(range(1, 36)), 'rendered': list(range(1, 14)),
            'browser': list(range(1, 21))}
    if not paths or any(not isinstance(p, str) or p not in LOCAL for p in paths):
        return full, 'comprehensive'
    selected, mode = existing(sorted(paths), manifests, inventory)
    if mode != 'presentation':
        return full, 'comprehensive'
    suites = COMMON.union(selected['browser'], *(LOCAL[p] for p in paths))
    return dict(full, browser=sorted(suites)), 'candidate-only'
