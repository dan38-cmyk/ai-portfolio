"""Read only aggregate measurements. Do not query services during page loads."""

from datetime import datetime, timezone
import json
from pathlib import Path
import time

from fastapi import APIRouter, Request

router = APIRouter()
DATA = Path("/var/lib/portfolio-status/checks.json")
NAMES = ("Portfolio", "API health", "Northline demo")


def stamp(epoch):
    """Use UTC consistently for the public history."""
    return datetime.fromtimestamp(epoch, timezone.utc).strftime("%d %b %Y, %H:%M UTC")


def summary(rows, now):
    """Report observed checks, leaving gaps unclassified."""
    rows = [r for r in rows if now - 30 * 86400 < r[0] <= now]
    if not rows:
        return {"services": [], "state": "Waiting for the first check"}
    last = rows[-1]
    stale = now - last[0] > 900
    services = []
    for i, name in enumerate(NAMES, 1):
        count = sum(row[i] is not None for row in rows)
        services.append(
            {
                "name": name,
                "ms": last[i],
                "passed": count,
                "rate": f"{100*count/len(rows):.2f}%",
                "label": (
                    "Unknown"
                    if stale
                    else "Available" if last[i] is not None else "Check failed"
                ),
            }
        )
    state = (
        "Checks overdue"
        if stale
        else "All checks passed" if None not in last else "A check failed"
    )
    return {
        "state": state,
        "services": services,
        "first": stamp(rows[0][0]),
        "latest": stamp(last[0]),
        "total": len(rows),
        "history": [(stamp(r[0]), r[1:]) for r in reversed(rows[-8:])],
    }


@router.get("/status", include_in_schema=False)
def status(request: Request):
    """Render the public measurement history."""
    try:
        rows = json.loads(DATA.read_text(encoding="utf8"))
    except (OSError, ValueError):
        rows = []
    return request.app.state.templates.TemplateResponse(
        request=request, name="status.html", context=summary(rows, time.time())
    )
