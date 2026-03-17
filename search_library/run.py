#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client


def curate_item(item: dict) -> dict:
    """Extract the useful fields from a library item search result."""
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

    return result


def main() -> None:
    """Search a library by free text and return curated results."""
    params = json.load(sys.stdin)
    query = params["query"]
    library_id = params["library_id"]

    data = abs_client.request(
        "GET",
        f"/api/libraries/{library_id}/search",
        params={"q": query, "limit": 10},
    )
    assert isinstance(data, dict)

    output: dict = {}

    # The key is "book" for book libraries and "podcast" for podcast libraries.
    items = data.get("book") or data.get("podcast") or []
    if items:
        output["items"] = [curate_item(item.get("libraryItem", item)) for item in items]

    authors = data.get("authors") or []
    if authors:
        output["authors"] = [
            {"id": a.get("id"), "name": a.get("name")} for a in authors
        ]

    series = data.get("series") or []
    # The API sometimes returns series entries with null id/name.
    series = [
        {"id": s.get("id"), "name": s.get("name")}
        for s in series
        if s.get("name")
    ]
    if series:
        output["series"] = series

    json.dump(output, sys.stdout)


main()
