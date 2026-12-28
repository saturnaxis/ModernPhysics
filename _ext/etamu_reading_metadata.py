"""Source inventory, parsed estimation, and HTML publication."""
import re
import json
from datetime import date
from decimal import Decimal, ROUND_CEILING
from collections import Counter
from pathlib import Path

FENCE = re.compile(r'^\s*(`{3,}|~{3,}|:{3,})\s*(?:\{([^}]+)\})?\s*(.*?)\s*$')
WORD = re.compile(r"[^\W\d_]+(?:[’'-][^\W\d_]+)*", re.UNICODE)
REFERENCE_HEADING = re.compile(r'^(?:reference(?:\s*:|\s*$)|supplemental review(?:\s*:|\s*$))', re.I)
MEDIA_TITLE = re.compile(r'watch:|youtube|khan\s*academy|interactive|simulation', re.I)
MEDIA = {'youtube', 'etamu-video', 'phet', 'iframe', 'video', 'audio', 'raw'}


def words(line):
    line = re.sub(r'\{sub-ref\}`[^`]*`', '', line)
    line = re.sub(r'\{[\w:-]+\}`([^`]+)`', lambda m: m[1].split('<')[0] if '<' in m[1] else '', line)
    line = re.sub(r'!\[[^]]*\]\([^)]*\)', '', line)
    line = re.sub(r'\[([^]]+)\]\([^)]*\)', r'\1', line)
    line = re.sub(r'\$[^$]*\$|`[^`]*`|<[^>]*>|https?://\S+', '', line)
    return len(WORD.findall(line))


def classify(notebook):
    counts = Counter(dict.fromkeys(('conceptual', 'examples', 'checkpoints', 'assignments', 'reference', 'multimedia', 'code_lines', 'outputs', 'example_count', 'media_blocks'), 0))
    diagnostics = []
    section = 'conceptual'
    for index, cell in enumerate(notebook['cells']):
        if 'remove-cell' in cell.get('metadata', {}).get('tags', []):
            continue
        source = ''.join(cell['source'])
        if cell['cell_type'] == 'code':
            counts['code_lines'] += len(source.splitlines())
            counts['outputs'] += len(cell.get('outputs', []))
            continue
        if cell['cell_type'] != 'markdown':
            continue
        stack = []
        math = None
        html_media = None
        lines = source.splitlines()
        for line_index, line in enumerate(lines):
            stripped = line.strip()
            if '{sub-ref}`wordcount-minutes`' in stripped: continue
            category = stack[-1][1] if stack else section
            if html_media:
                if re.search(r'</'+html_media+r'\s*>', line, re.I): html_media = None
                continue
            if math:
                if math in line: math = None
                continue
            if stack and stack[-1][1] == 'code':
                if stripped == stack[-1][0]: stack.pop()
                elif re.fullmatch(r'`{3,}|~{3,}', stripped) and stripped[0] == stack[-1][0][0] and len(stripped) > len(stack[-1][0]):
                    diagnostics.append(f'cell {index}: legacy implicit code closure'); stack.pop()
                    if stack and stripped == stack[-1][0]: stack.pop()
                else: counts['code_lines'] += 1
                continue
            match = FENCE.match(line)
            if match:
                fence, directive, title = match.groups()
                if stack and not directive and not title:
                    matches = [i for i, entry in enumerate(stack) if entry[0] == fence]
                    if matches:
                        if matches[-1] != len(stack)-1: diagnostics.append(f'cell {index}: legacy implicit directive closure')
                        del stack[matches[-1]:]; continue
                if not directive and not title and fence.startswith(':'):
                    diagnostics.append(f'cell {index}: unmatched colon fence'); continue
                # Inspect only the directive's leading option block, not nested content.
                options = {}
                for option_line in lines[line_index + 1:]:
                    option = re.match(r'^\s*:([\w-]+):\s*(.*)$', option_line)
                    if not option: break
                    options[option[1]] = option[2]
                if directive == 'etamu-tab-figure' and category not in ('math', 'code'):
                    counts[category] += words(options.get('caption', ''))
                if directive == 'admonition' and 'etamu-explore' in options.get('class', '').split() and category in ('conceptual', 'examples', 'multimedia'):
                    if category != 'multimedia': counts['media_blocks'] += 1
                    category = 'multimedia'
                elif directive == 'exercise' or (directive == 'admonition' and 'etamu-exercise' in options.get('class', '').split()):
                    category = 'examples' if category == 'conceptual' else category
                    if category == 'examples' and (not stack or stack[-1][1] != 'examples'): counts['example_count'] += 1
                elif directive in MEDIA or (directive == 'admonition' and MEDIA_TITLE.search(title)) or (directive == 'tab-item' and re.search('interactive|simulation', title, re.I)):
                    category = 'multimedia'; counts['media_blocks'] += 1
                elif directive == 'admonition' and re.search('checkpoint', title, re.I): category = 'checkpoints'
                elif directive in ('code', 'code-block', 'literalinclude') or not directive: category = 'code'
                elif directive == 'math': category = 'math'
                stack.append((fence, category)); continue
            if category in ('math', 'multimedia'): 
                if category == 'multimedia': counts[category] += words(line) if not stripped.startswith(':') else 0
                continue
            if stripped.startswith('$$'):
                if stripped.count('$$') == 1: math = '$$'
                continue
            m = re.match(r'\\begin\{([^}]+)\}', stripped)
            if m:
                end = r'\end{' + m[1] + '}'
                if end not in line: math = end
                continue
            m = re.search(r'<(iframe|video|audio|script)\b', line, re.I)
            if m:
                counts['media_blocks'] += 1
                if not re.search(r'</'+m[1]+r'\s*>', line, re.I): html_media = m[1]
                continue
            if stripped == '---caption---': continue
            if not stack and re.match(r'^##\s+', line):
                heading = line[3:].replace('*','').strip().lower()
                section = 'assignments' if re.match(r'in[- ]class|homework', heading) else 'reference' if REFERENCE_HEADING.match(heading) else 'conceptual'
                continue
            if re.match(r'^\s*(?:#{1,6}\s|:[\w-]+:|\([\w:-]+\)=|---\s*$)', line): continue
            counts[category] += words(line)
        if stack: diagnostics.append(f'cell {index}: unclosed fences {stack!r}')
        if math or html_media: diagnostics.append(f'cell {index}: unclosed math/media')
    return {'counts': dict(counts), 'diagnostics': diagnostics}


def chapter_paths(root):
    import yaml
    toc = yaml.safe_load((Path(root) / '_toc.yml').read_text())
    return [x['file'] + '.ipynb' for part in toc['parts'] for x in part['chapters'] if re.match(r'Chapter_\d+/', x['file'])]


def audit(root):
    root = Path(root)
    return {p: classify(json.loads((root / p).read_text())) for p in chapter_paths(root)}



def estimate_minutes(word_count, rate, increment=5):
    """Round upward, including exact boundaries and zero; reject invalid settings."""
    if isinstance(word_count, bool) or not isinstance(word_count, int) or word_count < 0:
        raise ValueError('word_count must be a nonnegative integer')
    if isinstance(increment, bool) or not isinstance(increment, int) or increment <= 0:
        raise ValueError('increment must be a positive integer')
    speed = Decimal(str(rate))
    if not speed.is_finite() or speed <= 0:
        raise ValueError('rate must be positive and finite')
    return int((Decimal(word_count) / speed / increment).to_integral_value(rounding=ROUND_CEILING)) * increment


def revision_date(path, revisions):
    """Explicit source-revision registry; never substitute build time or mtime."""
    value = revisions.get(path)
    if value is None:
        return None
    if not isinstance(value, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', value):
        raise ValueError(f'Invalid revision date for {path}')
    return date.fromisoformat(value).isoformat()


def load_revision_registry(root, chapter_paths):
    """Missing optional dates are harmless; corrupt supplied data is not."""
    path = Path(root) / 'Design/chapter-revision-dates.json'
    try:
        raw = path.read_text(encoding='utf-8')
    except FileNotFoundError:
        return {}
    def unique_pairs(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError(f'Duplicate revision registry key: {key}')
            result[key] = value
        return result
    try:
        revisions = json.loads(raw, object_pairs_hook=unique_pairs)
        if not isinstance(revisions, dict):
            raise ValueError('Expected a JSON object')
        if set(revisions) - set(chapter_paths):
            raise ValueError('Unknown chapter paths: ' + ', '.join(sorted(set(revisions) - set(chapter_paths))))
        for chapter in revisions:
            revision_date(chapter, revisions)
    except ValueError as exc:
        raise ValueError(f'Invalid revision registry {path}: {exc}') from exc
    return revisions


def estimates(root, conceptual_rate=150, example_rate=120, increment=5):
    root = Path(root)
    inventory = audit(root)
    revisions = load_revision_registry(root, inventory)
    for path, entry in inventory.items():
        counts = entry['counts']
        entry['estimate'] = {'conceptual_minutes': estimate_minutes(counts['conceptual'], conceptual_rate, increment), 'example_minutes': estimate_minutes(counts['examples'], example_rate, increment), 'revision_date': revision_date(path, revisions)}
    return inventory


def inspect_legacy_fences(root):
    """Use available CommonMark tokenizer to inspect flagged source cells.

    This is not MyST directive parsing: nested directive bodies are opaque to
    CommonMark. Report token evidence without asserting rendered validity.
    """
    from markdown_it import MarkdownIt
    parser = MarkdownIt('commonmark')
    result = []
    for path, entry in audit(root).items():
        notebook = json.loads((Path(root) / path).read_text())
        for diagnostic in entry['diagnostics']:
            index = int(re.match(r'cell (\d+):', diagnostic)[1])
            source = ''.join(notebook['cells'][index]['source'])
            tokens = parser.parse(source)
            result.append({'chapter': path, 'cell': index, 'diagnostic': diagnostic, 'commonmark_fences': [{'marker': t.markup, 'info': t.info, 'lines': t.map} for t in tokens if t.type == 'fence']})
    return result

def render_metadata(entry):
    """Render an inert HTML fragment for a validated inventory entry.

    Integration must enforce the parsed-MyST publication gate separately.
    """
    counts, estimate = entry['counts'], entry['estimate']
    reading, study, count = (estimate['conceptual_minutes'], estimate['example_minutes'], counts['example_count'])
    if any(type(n) is not int or n < 0 for n in (reading, study, count)):
        raise ValueError('Metadata values must be nonnegative integers')
    book = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24"><path d="M12 6v15M3 4c4-1 7 0 9 2 2-2 5-3 9-2v15c-4-1-7 0-9 2-2-2-5-3-9-2z"/></svg>'
    pencil = '<svg aria-hidden="true" focusable="false" viewBox="0 0 24 24"><path d="m4 16 12-12 4 4L8 20H4zM14 6l4 4"/></svg>'
    def item(icon, label, minutes, description):
        duration = f'~{minutes} min' if minutes else '0 min'
        return f'<div class="reading-metadata-item"><div class="reading-metadata-label">{icon}<span>{label}</span></div><div class="reading-metadata-duration">{duration}</div><div class="reading-metadata-description">{description}</div></div>'
    first = item(book, 'Before class', reading, 'Required conceptual reading')
    second = item(pencil, 'Worked examples', study, f'{count} example{"s" if count != 1 else ""} to study') if count else item(pencil, 'Worked examples', 0, 'No worked examples')
    revision = revision_date('chapter', {'chapter': estimate.get('revision_date')})
    footer = ''
    if revision:
        d = date.fromisoformat(revision)
        label = f'{d:%B} {d.day}, {d.year}'
        footer = f'<div class="reading-metadata-date">Last revised <time datetime="{revision}">{label}</time></div>'
    return f'<section class="etamu-reading-metadata" aria-label="Chapter reading estimates"><div class="reading-metadata-grid">{first}{second}</div>{footer}</section>'


def media_evidence(node):
    """Recognize explicit media markup, not arbitrary prose or ordinary images."""
    tag = node.tagname.lower()
    classes = set(node.get('classes', []))
    if classes.intersection({'video-wrapper', 'phet-wrapper', 'youtube', 'etamu-video'}):
        return True
    return tag == 'raw' and bool(re.search(r'<(?:iframe|video|audio)\b', node.astext(), re.I))


MEDIA_PROVIDER = re.compile(r"^(?:Flipping Physics|The Organic Chemistry Tutor|Dot Physics|The Efficient Engineer|Khan Academy)$", re.I)

def parsed_inventory(tree, evidence=None):
    """Count parsed prose and optionally retain node-level decision evidence."""
    from docutils import nodes
    counts = Counter(dict.fromkeys(('conceptual', 'examples', 'checkpoints', 'assignments', 'reference', 'multimedia', 'example_count'), 0))
    def record(node, category, reason, ancestry, count=0, text=''):
        if evidence is not None:
            evidence.append({'tag': node.tagname, 'classes': list(node.get('classes', [])), 'line': node.line, 'ancestry': ancestry, 'category': category, 'reason': reason, 'words': count, 'text': text})
    def contains_media(node):
        if isinstance(node, nodes.Text): return False
        return media_evidence(node) or any(contains_media(c) for c in node.children)
    def walk(node, category='conceptual', ancestry=()):
        if isinstance(node, nodes.Text): return
        classes = set(node.get('classes', []))
        tag = node.tagname.lower()
        title = next((c.astext() for c in node.children if isinstance(c, (nodes.title, nodes.rubric))), '')
        trail = (*ancestry, tag + (': ' + title if title else ''))
        reason = 'inherited'
        if isinstance(node, nodes.section) and category == 'conceptual':
            heading = title.lower()
            if re.match(r'in[- ]class|homework', heading): category, reason = 'assignments', 'assignment heading'
            elif REFERENCE_HEADING.match(heading): category, reason = 'reference', 'explicit reference heading'
        if tag in ('literal_block', 'math_block', 'raw', 'image', 'comment', 'system_message', 'target', 'title', 'rubric') or classes.intersection({'cell_input', 'cell_output', 'output', 'input', 'remove-cell', 'remove_cell'}):
            record(node, 'excluded', 'media markup' if media_evidence(node) else 'non-prose node', trail)
            return
        if category in ('conceptual', 'examples'):
            if 'checkpoint' in title.lower() or 'checkpoint' in classes or 'etamu-checkpoint' in classes: category, reason = 'checkpoints', 'checkpoint wrapper'
            elif tag in ('exercise', 'exercise_enumerable_node') or classes.intersection({'exercise', 'etamu-exercise'}):
                if category == 'conceptual': counts['example_count'] += 1
                category, reason = 'examples', 'exercise wrapper'
            elif 'etamu-explore' in classes:
                category, reason = 'multimedia', 'explicit Explore wrapper'
            elif (isinstance(node, nodes.Admonition) or tag == 'admonition' or 'admonition' in classes or tag in ('tab_item', 'tab-item')) and (MEDIA_TITLE.search(title) or MEDIA_PROVIDER.fullmatch(title) or (contains_media(node) and not any(isinstance(c, (nodes.paragraph, nodes.caption, nodes.math_block, nodes.figure, nodes.section)) for c in node.children))):
                category, reason = 'multimedia', 'dedicated media wrapper'
        if reason != 'inherited' or isinstance(node, nodes.section): record(node, category, reason, trail)
        if isinstance(node, (nodes.paragraph, nodes.caption)):
            text = node.astext()
            if 'words |' in text and 'min read' in text: return
            def prose(n):
                if isinstance(n, nodes.Text): return str(n)
                if isinstance(n, (nodes.math, nodes.literal, nodes.image, nodes.raw)): return ''
                return ''.join(prose(c) for c in n.children)
            text = prose(node)
            if category in ('conceptual', 'examples') and MEDIA_PROVIDER.fullmatch(text.strip()) and node.parent is not None and contains_media(node.parent):
                category = 'multimedia'
            count = len(WORD.findall(text))
            counts[category] += count
            record(node, category, 'prose', trail, count, text)
            return
        for child in node.children: walk(child, category, trail)
    walk(tree)
    return dict(counts)


def comparison(source, parsed):
    keys = ('conceptual', 'examples', 'checkpoints', 'assignments', 'reference', 'multimedia', 'example_count')
    return {k: {'source': source[k], 'parsed': parsed[k], 'delta': parsed[k]-source[k]} for k in keys}


EXAMPLE_BASELINE = (0, 8, 11, 7, 9, 10, 8, 8, 0, 1, 6, 0)
NATIVE_METADATA = re.compile(r'^.+?\|\s*[\d,]+\s+words\s*\|\s*\d+\s+min read\s*$')


def parsed_entry(path, counts, revisions):
    expected = EXAMPLE_BASELINE[int(path.split('/')[0].split('_')[1])-1]
    if counts['example_count'] != expected:
        raise ValueError(f'Worked-example baseline mismatch: {path}: expected {expected}')
    return {'counts': counts, 'estimate': {'conceptual_minutes': estimate_minutes(counts['conceptual'], 150), 'example_minutes': estimate_minutes(counts['examples'], 120), 'revision_date': revision_date(path, revisions)}}


def replace_native_metadata(tree, entry, expect_native):
    from docutils import nodes
    matches = [n for n in tree.findall(nodes.paragraph) if NATIVE_METADATA.fullmatch(n.astext().strip())]
    fragment = nodes.raw('', render_metadata(entry), format='html')
    if len(matches) != int(expect_native):
        raise ValueError(f'Unexpected native chapter metadata count: {len(matches)}')
    if matches:
        matches[0].replace_self(fragment)
        return
    # Chapters 4–12 lack the old metadata line. Insert immediately after
    # the document's first (chapter-level) title, never into the notebook.
    titles = list(tree.findall(nodes.title))
    if not titles or not isinstance(titles[0].parent, (nodes.document, nodes.section)):
        raise ValueError('Missing chapter title for reading metadata')
    parent = titles[0].parent
    parent.insert(parent.index(titles[0]) + 1, fragment)

def publish_metadata(app, tree, docname):
    if app.builder.format != 'html': return
    path = docname + '.ipynb'
    # The TOC, not a directory glob, determines publication scope.
    paths = chapter_paths(app.srcdir)
    if path not in paths: return
    revisions = load_revision_registry(app.srcdir, paths)
    counts = parsed_inventory(app.env.get_doctree(docname))
    replace_native_metadata(tree, parsed_entry(path, counts, revisions), path.split('/')[0] in {'Chapter_1', 'Chapter_2', 'Chapter_3'})


def audit_build(app, exception):
    if exception is not None or app.builder.format != 'html': return
    root = Path(app.srcdir)
    inventory = estimates(root)
    report = {}
    for path, entry in inventory.items():
        docname = str(Path(path).with_suffix(''))
        if docname not in app.env.found_docs:
            report[path] = {'error': 'missing parsed chapter'}
            continue
        evidence = []
        parsed = parsed_inventory(app.env.get_doctree(docname), evidence)
        report[path] = {'comparison': comparison(entry['counts'], parsed), 'source_diagnostics': entry['diagnostics'], 'parsed_evidence': evidence, 'estimate': parsed_entry(path, parsed, load_revision_registry(root, inventory))['estimate']}
    output = Path(app.outdir).parent / 'reading-parsed-audit.json'
    output.write_text(json.dumps({'publication_enabled': True, 'chapters': report}, indent=2)+'\n', encoding='utf-8')


def setup(app):
    app.connect('doctree-resolved', publish_metadata)
    app.connect('build-finished', audit_build)
    return {'version': '1.3.06.04.01', 'parallel_read_safe': True, 'parallel_write_safe': True}


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument('--conceptual-rate', type=float, default=150)
    parser.add_argument('--example-rate', type=float, default=120)
    parser.add_argument('--increment', type=int, default=5)
    args = parser.parse_args()
    print(json.dumps(estimates(Path(__file__).resolve().parents[1], args.conceptual_rate, args.example_rate, args.increment), indent=2))
