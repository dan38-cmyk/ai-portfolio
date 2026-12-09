"""Readiness check after rollout; never calls paid generation or edits a server."""

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def inspect(portfolio, rag):
    """Check new article routes/interface before requesting evidence-only retrieval."""
    checks = []

    def get(url):
        with urlopen(url, timeout=15) as response:
            return response.read().decode("utf-8")

    for path, marker in (
        ("/projects", "Work you can inspect."),
        ("/projects/portfolio", "Making relevant experience easy to find."),
        ("/projects/sql-assistant", "Ask a question. Inspect the evidence."),
        (
            "/projects/lecture-to-learning",
            "From lecture to reviewable learning material.",
        ),
    ):
        try:
            passed = marker in get(portfolio.rstrip("/") + path)
        except (HTTPError, URLError, TimeoutError):
            passed = False
        checks.append({"check": path, "passed": passed})

    try:
        interface = get(rag.rstrip("/") + "/")
        health = json.loads(get(rag.rstrip("/") + "/health"))
        ready = "Inspect evidence only" in interface and "stored_chunks" in health
        checks.append(
            {"check": "new RAG interface and health deployed", "passed": ready}
        )
        if ready:
            request = Request(
                rag.rstrip("/") + "/ask",
                data=json.dumps(
                    {
                        "question": "How do I filter groups after calculating totals?",
                        "use_model": False,
                    }
                ).encode(),
                headers={"Content-Type": "application/json"},
            )
            with urlopen(request, timeout=15) as response:
                evidence = json.load(response)
            checks.append(
                {
                    "check": "evidence-only retrieval",
                    "passed": evidence.get("status") == "retrieval_only"
                    and bool(evidence.get("retrieved_chunks")),
                }
            )
    except (HTTPError, URLError, TimeoutError, ValueError):
        checks.append(
            {"check": "new RAG interface and health deployed", "passed": False}
        )
    return {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "checks": checks,
        "limits": (
            "No model request or server change. Does not establish human usability "
            "or new model-answer correctness."
        ),
    }


def main():
    """Print a bounded rollout receipt; optionally save it without runtime secrets."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--portfolio", default="https://dan38.duckdns.org")
    parser.add_argument("--rag", default="http://159.223.105.162")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = inspect(args.portfolio, args.rag)
    serialized = json.dumps(result, indent=2)
    if args.output:
        args.output.write_text(serialized + "\n", encoding="utf-8")
    print(serialized)
    raise SystemExit(0 if all(item["passed"] for item in result["checks"]) else 1)


if __name__ == "__main__":
    main()
