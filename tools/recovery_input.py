"""Validate independently supplied dispatch custody before any remote access."""
import hashlib
import json
import os
from pathlib import Path
import sys

from live_retention_rehearsal import validate_custody, CustodyError


def materialize(event_path, environment, output):
    event = json.loads(Path(event_path).read_bytes())
    inputs = event.get("inputs")
    supplied = inputs.get("external_custody") if isinstance(inputs, dict) else None
    env = environment.get("EXTERNAL_CUSTODY")
    for label, value in (("event", supplied), ("environment", env)):
        raw = value.encode("utf-8") if isinstance(value, str) else b""
        print(f"Custody {label}: present={isinstance(value, str)} bytes={len(raw)} sha256={hashlib.sha256(raw).hexdigest()}")
    if not isinstance(supplied, str) or not supplied.strip():
        raise ValueError("empty event custody")
    if not isinstance(env, str) or not env.strip():
        raise ValueError("empty environment custody")
    if supplied != env:
        raise ValueError("event/environment custody mismatch")
    try:
        custody = json.loads(supplied)
    except json.JSONDecodeError:
        raise ValueError("invalid custody JSON") from None
    validate_custody(custody)
    with Path(output).open("xb") as stream:
        stream.write(supplied.encode("utf-8"))
        stream.flush()
        os.fsync(stream.fileno())


if __name__ == "__main__":
    try:
        materialize(os.environ["GITHUB_EVENT_PATH"], os.environ, sys.argv[1])
    except (ValueError, CustodyError, OSError, KeyError, TypeError) as exc:
        print("RECOVERY_INPUT_REJECT: " + str(exc), file=sys.stderr)
        sys.exit(42)
