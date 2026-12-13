"""Collect anonymous public service measurements for the status page."""

import json
from pathlib import Path
import time
import urllib.request
import http.client
import sys

BASE = "https://dan38.duckdns.org"
TARGETS = [
    ("/", b"Daniel Nizami"),
    ("/health", b'"status":"ok"'),
    ("/northline/", b"Northline"),
]


def measure(path, marker):
    """Measure the HTTPS round trip without making AI requests."""
    start = time.monotonic()
    try:
        with urllib.request.urlopen(BASE + path, timeout=9) as response:
            if response.status == 200 and marker in response.read(500000):
                return round((time.monotonic() - start) * 1000)
    except (OSError, http.client.HTTPException):
        pass
    return None


def sample(folder):
    """Save timestamps, durations and failures only."""
    path = folder / "checks.json"
    rows = json.loads(path.read_text()) if path.exists() else []
    now = int(time.time())
    rows = [row for row in rows if row[0] > now - 30 * 86400]
    rows.append([now] + [measure(*target) for target in TARGETS])
    pending = folder / "checks.tmp"
    pending.write_text(json.dumps(rows[-8640:], separators=(",", ":")))
    pending.replace(path)


if __name__ == "__main__":
    sample(Path(sys.argv[1]))
