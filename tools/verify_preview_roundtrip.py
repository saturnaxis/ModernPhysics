"""Same-run packaging verification, not independent publication authorization."""
import sys
from pathlib import Path
import json
from publish_preview import canonical, digest, verify

def check(original, downloaded):
    original, downloaded = Path(original), Path(downloaded)
    if {p.name for p in downloaded.iterdir()} != {"html", "manifest.json", "validation.json"}:
        raise ValueError("unexpected candidate payload")
    for name in ("manifest.json", "validation.json"):
        if (original/name).read_bytes() != (downloaded/name).read_bytes():
            raise ValueError("artifact metadata differs: " + name)
    record = json.loads((original/"manifest.json").read_bytes())
    anchor = digest(canonical(record))
    verify(original/"html", record, anchor)
    verify(downloaded/"html", record, anchor)
    print("Candidate round-trip verified; not promotion eligible.")

if __name__ == "__main__":
    check(*sys.argv[1:])
