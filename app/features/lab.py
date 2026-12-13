"""Small public demos and cached public activity. No recruiter submissions."""

from datetime import datetime, timezone
import json
from pathlib import Path
import time

from fastapi import APIRouter, HTTPException, Request

router = APIRouter()
PAGES = {
    "inventory": "Inventory",
    "architecture": "Architecture",
    "recovery": "Recovery",
    "evaluation": "AI evaluation",
    "match": "Job matcher",
    "activity": "GitHub",
}
CACHE = Path("/var/lib/portfolio-status/activity.json")


def activity():
    """Use a bounded local cache. Page views never send requests to GitHub."""
    try:
        data = json.loads(CACHE.read_text(encoding="utf8"))
        data["updated"] = datetime.fromtimestamp(data["at"], timezone.utc).strftime(
            "%d %b, %H:%M UTC"
        )
        data["stale"] = time.time() - data["at"] > 7200
        return data
    except (OSError, KeyError, ValueError, TypeError):
        return None


@router.get("/lab", include_in_schema=False)
@router.get("/lab/{page}", include_in_schema=False)
def lab(request: Request, page: str = "inventory"):
    """Select from the six known public demonstrations."""
    if page not in PAGES:
        raise HTTPException(404)
    return request.app.state.templates.TemplateResponse(
        request=request,
        name="lab.html",
        context={
            "page": page,
            "pages": PAGES,
            "repo": activity() if page == "activity" else None,
            "results": (
                json.loads(
                    (Path(__file__).parents[1] / "evaluation.json").read_text(
                        encoding="utf8"
                    )
                )
                if page == "evaluation"
                else []
            ),
        },
    )
