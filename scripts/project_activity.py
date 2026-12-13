"""Build a small read-only GitHub feed from this one public repository."""

import json
from pathlib import Path
import re
import sys
import time
from urllib.request import Request, urlopen

API = "https://api.github.com/repos/dan38-cmyk/ai-portfolio"


def public(path):
    """Use only public, unauthenticated metadata."""
    request = Request(
        API + path,
        headers={
            "User-Agent": "Daniel-portfolio-status",
            "Accept": "application/vnd.github+json",
        },
    )
    with urlopen(request, timeout=10) as response:
        return json.load(response)


def snapshot():
    """Avoid raw responses, identity fields, messages containing contact data and logs."""
    commits = []
    for item in public("/commits?per_page=6&sha=main"):
        commit = item["commit"]
        title = commit["message"].splitlines()[0][:125]
        if re.search(
            r"@|https?://|\d{3}[- .)]*\d{3}[- .]*\d{4}|[a-zA-Z0-9_-]{30,}", title
        ):
            title = "Repository update"
        commits.append(
            {
                "sha": item["sha"],
                "title": title,
                "date": commit["committer"]["date"][:10],
            }
        )
    runs = {}
    for row in public("/actions/runs?per_page=60&branch=main")["workflow_runs"]:
        if row["name"] in {
            "Check",
            "Public site availability",
            "Dependency audit",
            "pages build and deployment",
        }:
            runs.setdefault(
                row["name"],
                {
                    "id": int(row["id"]),
                    "name": row["name"],
                    "status": row["conclusion"] or row["status"],
                    "date": row["created_at"][:10],
                },
            )
    counts = public("/languages")
    total = sum(counts.values()) or 1
    languages = [(k, round(100 * v / total, 1)) for k, v in list(counts.items())[:6]]
    return {
        "at": int(time.time()),
        "commits": commits,
        "checks": list(runs.values()),
        "languages": languages,
    }


if __name__ == "__main__":
    output = Path(sys.argv[1]) / "activity.json"
    temp = output.with_suffix(".pending")
    temp.write_text(json.dumps(snapshot()), encoding="utf8")
    temp.replace(output)
