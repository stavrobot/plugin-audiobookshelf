#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client

_TOP_ITEMS_LIMIT = 10


def main() -> None:
    """Fetch the user's listening statistics and return a curated summary."""
    # get_listening_stats takes no parameters, but stdin must still be consumed.
    json.load(sys.stdin)

    data = abs_client.request("GET", "/api/me/listening-stats")
    assert isinstance(data, dict)

    raw_items = data.get("items", {})
    # items is a dict keyed by item ID; sort by timeListening descending and take top 10.
    curated_items = sorted(
        [
            {
                "timeListening": item.get("timeListening"),
                "title": item.get("mediaMetadata", {}).get("title"),
            }
            for item_id, item in raw_items.items()
        ],
        key=lambda item: item.get("timeListening") or 0,
        reverse=True,
    )[:_TOP_ITEMS_LIMIT]

    json.dump(
        {
            "totalTime": data.get("totalTime"),
            "today": data.get("today"),
            "dayOfWeek": data.get("dayOfWeek"),
            "items": curated_items,
        },
        sys.stdout,
    )


main()
