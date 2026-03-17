#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client


def curate_item(item: dict) -> dict:
    """Extract the useful fields from an in-progress library item."""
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

    media_progress = item.get("mediaProgress")
    if media_progress:
        result["progress"] = {
            "progress": media_progress.get("progress"),
            "currentTime": media_progress.get("currentTime"),
            "duration": media_progress.get("duration"),
            "isFinished": media_progress.get("isFinished"),
            "lastUpdate": media_progress.get("lastUpdate"),
        }

    # recentEpisode is only present for podcasts.
    recent_episode = item.get("recentEpisode")
    if recent_episode:
        episode_title = recent_episode.get("title")
        if episode_title:
            result["recentEpisode"] = {"title": episode_title}

    return result


def main() -> None:
    """Fetch items the user is currently listening to and return curated results."""
    # get_items_in_progress takes no parameters, but stdin must still be consumed.
    json.load(sys.stdin)

    data = abs_client.request("GET", "/api/me/items-in-progress")
    assert isinstance(data, dict)

    items = [curate_item(item) for item in data.get("libraryItems", [])]
    json.dump({"items": items}, sys.stdout)


main()
