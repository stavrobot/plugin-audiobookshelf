#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import re
import sys

sys.path.insert(0, "..")
import abs_client

_DESCRIPTION_MAX_LENGTH = 500


def curate_item(item: dict) -> dict:
    """Extract the useful fields from an expanded library item response."""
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

    description = metadata.get("description")
    if description:
        description = re.sub(r"<[^>]+>", "", description)
        if len(description) > _DESCRIPTION_MAX_LENGTH:
            description = description[:_DESCRIPTION_MAX_LENGTH] + "…"
        result["description"] = description

    duration = media.get("duration")
    if duration is not None:
        result["duration"] = duration

    genres = metadata.get("genres")
    if genres:
        result["genres"] = genres

    published_year = metadata.get("publishedYear")
    if published_year:
        result["publishedYear"] = published_year

    # narratorName is only present on books.
    narrator = metadata.get("narratorName")
    if narrator:
        result["narrator"] = narrator

    # userMediaProgress is included when the request uses include=progress.
    user_progress = item.get("userMediaProgress")
    if user_progress:
        result["progress"] = {
            "progress": user_progress.get("progress"),
            "currentTime": user_progress.get("currentTime"),
            "isFinished": user_progress.get("isFinished"),
            "lastUpdate": user_progress.get("lastUpdate"),
        }

    return result


def main() -> None:
    """Fetch a single library item with progress and return curated details."""
    params = json.load(sys.stdin)
    item_id = params["item_id"]

    data = abs_client.request(
        "GET",
        f"/api/items/{item_id}",
        params={"expanded": 1, "include": "progress"},
    )
    assert isinstance(data, dict)

    json.dump(curate_item(data), sys.stdout)


main()
