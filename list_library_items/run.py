#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client


def curate_item(item: dict) -> dict:
    """Extract the useful fields from a library item list result."""
    media = item.get("media", {})
    metadata = media.get("metadata", {})

    result: dict = {"id": item.get("id"), "mediaType": item.get("mediaType")}

    title = metadata.get("title")
    if title:
        result["title"] = title

    # Books have authorName; podcasts have author.
    author = metadata.get("authorName") or metadata.get("author")
    if author:
        result["author"] = author

    duration = media.get("duration")
    if duration is not None:
        result["duration"] = duration

    num_episodes = media.get("numEpisodes")
    if num_episodes is not None:
        result["numEpisodes"] = num_episodes

    return result


def main() -> None:
    """List items in a library sorted by title and return curated results."""
    params = json.load(sys.stdin)
    library_id = params["library_id"]
    limit = params.get("limit", 25)

    data = abs_client.request(
        "GET",
        f"/api/libraries/{library_id}/items",
        params={"limit": limit, "sort": "media.metadata.title"},
    )
    assert isinstance(data, dict)

    items = [curate_item(item) for item in data.get("results", [])]
    json.dump({"items": items}, sys.stdout)


main()
