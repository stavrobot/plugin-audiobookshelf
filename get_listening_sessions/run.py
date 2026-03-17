#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client

_DEFAULT_LIMIT = 10


def main() -> None:
    """Fetch recent listening sessions and return curated results."""
    params = json.load(sys.stdin)
    limit = params.get("limit", _DEFAULT_LIMIT)

    data = abs_client.request(
        "GET",
        "/api/me/listening-sessions",
        params={"itemsPerPage": limit},
    )
    assert isinstance(data, dict)

    sessions = [
        {
            "displayTitle": session.get("displayTitle"),
            "displayAuthor": session.get("displayAuthor"),
            "date": session.get("date"),
            "timeListening": session.get("timeListening"),
        }
        for session in data.get("sessions", [])
    ]

    json.dump({"total": data.get("total"), "sessions": sessions}, sys.stdout)


main()
