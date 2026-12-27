"""Remove only allowlisted, obsolete Thebe scripts from generated book HTML.

No HTML reserialization. Analyze the entire book before modifying any page.
Unknown Thebe registrations remain deployment blockers.
"""
import argparse
import hashlib
from html.parser import HTMLParser
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from check_book import Media, script_errors

BOOTSTRAP = ('const THEBE_JS_URL = "https://unpkg.com/thebe@0.8.2/lib/index.js"; '
             'const thebe_selector = ".thebe,.cell"; '
             'const thebe_selector_input = "pre"; '
             'const thebe_selector_output = ".output, .cell_output"')
# Observed config schema: original book repo or default Binder example;
# allow the generated root directory "./." as well as notebook directories.
CONFIG = re.compile(
    r'\s*\{\s*requestKernel:\s*true,\s*binderOptions:\s*\{\s*'
    r'(?:repo:\s*"saturnaxis/ModernPhysics",\s*ref:\s*"main"|repo:\s*"binder-examples/jupyter-stacks-datascience",\s*ref:\s*"master"),\s*\},\s*'
    r'codeMirrorConfig:\s*\{\s*theme:\s*"abcdef",\s*mode:\s*"python"\s*\},\s*'
    r'kernelOptions:\s*\{\s*name:\s*"python3",\s*path:\s*"\./(?:\.|(?:[A-Za-z0-9_-]+/)*[A-Za-z0-9_-]*)"\s*\},\s*'
    r'predefinedOutput:\s*true\s*\}\s*'
)
LOADER = re.compile(r'(?:\.\./)*_static/sphinx-thebe\.js(?:\?v=[0-9a-f]{8})?')


def digest(data):
    return hashlib.sha256(data).hexdigest()


class ScriptSpans(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=False)
        self.html = html
        self.lines = [0]
        self.lines.extend(m.end() for m in re.finditer('\n', html))
        self.active = None
        self.scripts = []

    def char_offset(self):
        line, column = self.getpos()
        return self.lines[line-1] + column

    def handle_starttag(self, tag, attrs):
        if tag == 'script':
            start = self.char_offset()
            self.active = (start, start + len(self.get_starttag_text()), attrs)

    def handle_endtag(self, tag):
        if tag == 'script' and self.active is not None:
            start, body_start, attrs = self.active
            body_end = self.char_offset()
            end = self.html.index('>', body_end) + 1
            self.scripts.append((start, end, attrs, self.html[body_start:body_end]))
            self.active = None


def classify(attrs, body):
    a = dict(attrs)
    src = a.get('src') or ''
    kind = a.get('type') or ''
    suspicious = ('thebe' in src.lower() or 'thebe' in kind.lower()
                  or bool(re.search(r'\b(?:THEBE_JS_URL|thebe_selector(?:_input|_output)?|thebelab|thebe)\b', body, re.I)))
    if not suspicious:
        return None
    if len(a) != len(attrs):
        raise ValueError('Duplicate attributes in Thebe script')
    if not a and body.strip().rstrip(';') == BOOTSTRAP:
        return 'bootstrap'
    if (set(a) <= {'src', 'async'} and LOADER.fullmatch(src)
            and ('async' not in a or a['async'] in (None, '', 'async'))
            and not body.strip()):
        return 'loader'
    if a == {'type': 'text/x-thebe-config'} and CONFIG.fullmatch(body):
        return 'kernel-config'
    raise ValueError('Unrecognized Thebe script; refusing to remove it')


def clean(data):
    html = data.decode('utf-8')
    parser = ScriptSpans(html)
    parser.feed(html)
    parser.close()
    if parser.active is not None:
        raise ValueError('Unclosed script element')
    removals = []
    for start, end, attrs, body in parser.scripts:
        try:
            kind = classify(attrs, body)
        except ValueError as exc:
            raise ValueError(f'line {html.count(chr(10), 0, start)+1}: {exc}') from exc
        if kind:
            removals.append({'kind': kind, 'line': html.count('\n', 0, start)+1,
                             'start': start, 'end': end,
                             'sha256': digest(html[start:end].encode('utf-8')),
                             'src': dict(attrs).get('src')})
    result = html
    # Preserve every character outside the exact removed script spans.
    for item in reversed(removals):
        result = result[:item['start']] + result[item['end']:]
    parsed = Media()
    parsed.feed(result)
    if script_errors(parsed.scripts):
        raise ValueError('Thebe initialization remains after cleanup')
    return result.encode('utf-8'), removals


def process(root, report):
    root = root.resolve()
    if report.resolve().is_relative_to(root):
        raise ValueError('Diagnostic report must be outside the deployment tree')
    records, errors, changes = [], [], []
    if not (root / 'index.html').is_file():
        errors.append('Missing generated index.html')
    # Only book pages, not embedded HTML activities in _static or other
    # Sphinx asset/source directories.
    for path in sorted(root.rglob('*.html')):
        rel = path.relative_to(root)
        if any(part.startswith('_') for part in rel.parts[:-1]):
            continue
        try:
            if path.is_symlink() or not path.resolve().is_relative_to(root):
                raise ValueError('Unexpected symlink or path outside output root')
            before = path.read_bytes()
            after, removals = clean(before)
            records.append({'page': rel.as_posix(), 'before_sha256': digest(before),
                            'after_sha256': digest(after), 'removals': removals})
            if removals:
                changes.append((path, after))
        except (ValueError, OSError) as exc:
            errors.append(f'{rel}: {exc}')
    applied = 0
    if not errors:
        for path, after in changes:
            try:
                path.write_bytes(after)
                applied += 1
            except OSError as exc:
                errors.append(f'{path.relative_to(root)}: {exc}')
                break
    result = {'status': 'failed' if errors else 'passed', 'pages_scanned': len(records),
              'pages_planned': len(changes), 'pages_changed': applied,
              'scripts_planned_for_removal': sum(len(r['removals']) for r in records),
              'pages': records, 'errors': errors}
    report.write_text(json.dumps(result, indent=2) + '\n', encoding='utf-8')
    print(f"Thebe cleanup: {len(records)} pages scanned; {applied} pages changed; {len(errors)} errors")
    for error in errors:
        print(error)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--html', type=Path, required=True)
    parser.add_argument('--report', type=Path, required=True)
    args = parser.parse_args()
    if process(args.html, args.report)['errors']:
        raise SystemExit(1)


if __name__ == '__main__':
    main()
