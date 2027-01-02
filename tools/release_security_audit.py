"""Strict release audit: only listed, unexpired advisories may pass.

Usage: release_security_audit.py LABEL [pip-audit arguments]
"""
from datetime import date, datetime, timedelta, timezone
import json
from pathlib import Path
import sys

from milestone_security_exception import audit, unique

EXCEPTIONS = Path(__file__).with_name("security_exceptions.json")
OUTPUT = Path("_build/security-audit/decisions")
MAX_DAYS = 100
FIELDS = {"package", "version", "advisory", "expires", "reason"}


def active(rows, today):
    """Return {(package, version): {CVE}} for exceptions in force today."""
    if not isinstance(rows, list):
        raise ValueError("exceptions must be a list")
    allowed, seen = {}, set()
    for row in rows:
        if not isinstance(row, dict) or set(row) != FIELDS or any(
                not isinstance(v, str) or not v.strip() for v in row.values()):
            raise ValueError("invalid exception record")
        if not row["advisory"].startswith("CVE-"):
            raise ValueError("exception needs a CVE identifier")
        key = (row["package"], row["version"])
        if (key, row["advisory"]) in seen:
            raise ValueError("duplicate exception")
        seen.add((key, row["advisory"]))
        expires = date.fromisoformat(row["expires"])
        if expires > today + timedelta(days=MAX_DAYS):
            raise ValueError(f"exception lasts more than {MAX_DAYS} days: {row['advisory']}")
        if expires < today:
            print("EXPIRED_EXCEPTION", row["package"], row["advisory"], row["expires"], flush=True)
            continue
        allowed.setdefault(key, set()).add(row["advisory"])
    return allowed


def main(argv):
    label, *args = argv
    if label not in ("installed", "figures", "manim"):
        raise ValueError("unknown audit label")
    rows = json.loads(EXCEPTIONS.read_text(encoding="utf-8"), object_pairs_hook=unique)
    allowed = active(rows, datetime.now(timezone.utc).date())
    OUTPUT.mkdir(parents=True, exist_ok=True)
    return 0 if audit(OUTPUT, label, args, allowed) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
