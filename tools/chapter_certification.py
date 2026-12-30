"""Non-promoting certification primitives. Trust anchors must come from protected CI."""
import hashlib
import json
import re
from pathlib import Path

def digest(data):
    return hashlib.sha256(data).hexdigest()

def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()

def fingerprint(root, paths):
    root = Path(root).resolve()
    result = {}
    for name in sorted(set(paths)):
        path = root / name
        if Path(name).is_absolute() or ".." in Path(name).parts or path.is_symlink() or not path.is_file() or not path.resolve().is_relative_to(root):
            raise ValueError("Unverifiable dependency: " + name)
        result[name] = digest(path.read_bytes())
    if not result:
        raise ValueError("Empty dependency inventory")
    return result

def dependency_closure(graph, chapter):
    pending = [chapter]
    seen = set()
    while pending:
        node = pending.pop()
        if node in seen:
            continue
        if node not in graph:
            raise ValueError("Unknown dependency: " + node)
        seen.add(node)
        pending.extend(graph[node])
    return sorted(seen)

def snapshot(source, rendered, components, runtime, tests):
    groups = dict(source=source, rendered=rendered, components=components,
                  runtime=runtime, tests=tests)
    for name, values in groups.items():
        if not isinstance(values, dict) or not values or any(
            not isinstance(v, str) or not re.fullmatch("[0-9a-f]{64}", v)
            for v in values.values()
        ):
            raise ValueError("Incomplete fingerprint group: " + name)
    return digest(canonical(groups))

def verify(record, expected_chapter, expected_snapshot, trusted_receipt_sha, receipt_bytes):
    """Fail closed; caller supplies independently authenticated receipt digest.
    A focused diagnostic is never a production certification receipt.
    """
    try:
        if not trusted_receipt_sha or digest(receipt_bytes) != trusted_receipt_sha:
            return False
        receipt = json.loads(receipt_bytes)
        if set(record) != {"schema", "chapter", "snapshot", "receipt_sha256"}:
            return False
        return (record["schema"] == 1 and record["chapter"] == expected_chapter
                and record["snapshot"] == expected_snapshot
                and record["receipt_sha256"] == trusted_receipt_sha
                and receipt["chapter"] == expected_chapter
                and receipt["snapshot"] == expected_snapshot
                and receipt["success"] is True
                and receipt["promotion_eligible"] is True
                and receipt["complete_browser_coverage"] is True)
    except (TypeError, ValueError, KeyError, AttributeError):
        return False
