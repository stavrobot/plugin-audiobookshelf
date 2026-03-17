#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import re
import sys

sys.path.insert(0, "..")
import abs_client


def main() -> None:
    """Get a playlist's details and its items with title and author."""
    params = json.load(sys.stdin)
    playlist_id = params["playlist_id"]

    data = abs_client.request("GET", f"/api/playlists/{playlist_id}")
    assert isinstance(data, dict)

    result: dict = {
        "id": data.get("id"),
        "name": data.get("name"),
    }

    description = data.get("description")
    if description:
        result["description"] = re.sub(r"<[^>]+>", "", description)

    items = []
    for item in data.get("items", []):
        library_item = item.get("libraryItem", {})
        metadata = library_item.get("media", {}).get("metadata", {})
        # Books have authorName; podcasts have author.
        author = metadata.get("authorName") or metadata.get("author")
        entry: dict = {
            "libraryItemId": item.get("libraryItemId"),
            "title": metadata.get("title"),
        }
        if author:
            entry["author"] = author
        items.append(entry)

    result["items"] = items
    json.dump(result, sys.stdout)


main()
