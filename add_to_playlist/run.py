#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client


def main() -> None:
    """Add a library item to a playlist and return the updated playlist summary."""
    params = json.load(sys.stdin)
    playlist_id = params["playlist_id"]
    item_id = params["item_id"]

    data = abs_client.request(
        "POST",
        f"/api/playlists/{playlist_id}/batch/add",
        json_body={"items": [{"libraryItemId": item_id}]},
    )
    assert isinstance(data, dict)

    json.dump(
        {
            "id": data.get("id"),
            "name": data.get("name"),
            "itemCount": len(data.get("items", [])),
        },
        sys.stdout,
    )


main()
