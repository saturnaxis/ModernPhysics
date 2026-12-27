"""Prevent identical Thebe bootstrap registrations before HTML serialization."""
import re

THEBE = re.compile(r'\bconst\s+THEBE_JS_URL\s*=')


def unique_thebe_scripts(scripts):
    result = []
    seen = set()
    for script in scripts:
        attrs = getattr(script, 'attributes', {})
        body = attrs.get('body') or ''
        if THEBE.search(body):
            # Only identical registrations may be removed. Conflicting settings
            # must fail the rendered integrity check, not be silently resolved.
            key = (getattr(script, 'filename', None), body, repr(sorted(attrs.items())))
            if key in seen:
                continue
            seen.add(key)
        result.append(script)
    return result


def on_page_context(app, pagename, templatename, context, doctree):
    if 'script_files' in context:
        context['script_files'] = unique_thebe_scripts(context['script_files'])


def setup(app):
    app.connect('html-page-context', on_page_context, priority=9999)
    return {'version': '1.0', 'parallel_read_safe': True, 'parallel_write_safe': True}
