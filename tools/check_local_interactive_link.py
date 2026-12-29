"""Verify local iframe and fallback resources, including Sphinx download copies."""
from urllib.parse import unquote, urlsplit
import hashlib


def local_target(page, root, value):
    url = urlsplit(value)
    path = unquote(url.path)
    if url.scheme or url.netloc or not path or path.startswith(('/', '\\')) or '\\' in path:
        raise ValueError(f"Not a relative local resource: {value!r}")
    target = (page.parent / path).resolve()
    if not target.is_relative_to(root.resolve()) or not target.is_file():
        raise ValueError(f"Missing or out-of-tree resource: {value!r} -> {target}")
    return target


def verify_interactive_link(page, root, src, links, active):
    expected = hashlib.sha256(active.read_bytes()).digest()
    target = local_target(page, root, src)
    if target.name != active.name or hashlib.sha256(target.read_bytes()).digest() != expected:
        raise AssertionError(f"Iframe does not match approved resource: {src!r}")
    for href in links:
        try:
            fallback = local_target(page, root, href)
        except ValueError:
            continue
        if fallback.name == active.name and hashlib.sha256(fallback.read_bytes()).digest() == expected:
            return
    raise AssertionError(f"No local fallback matching approved iframe {src!r}; detected links: {links!r}")
