#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import re
import sys

sys.path.insert(0, "..")
import abs_client


_DESCRIPTION_MAX_LENGTH = 300


def _strip_html(text: str) -> str:
    """Remove HTML tags from a string."""
    return re.sub(r"<[^>]+>", "", text)


def curate_book(book: dict) -> dict:
    """Extract the useful fields from an external book metadata result."""
    result: dict = {}

    for field in ("title", "author", "publishedYear"):
        value = book.get(field)
        if value:
            result[field] = value

    description = book.get("description")
    if description:
        description = _strip_html(description)
        if len(description) > _DESCRIPTION_MAX_LENGTH:
            description = description[:_DESCRIPTION_MAX_LENGTH] + "…"
        result["description"] = description

    return result


def main() -> None:
    """Search external metadata providers for book info and return curated results."""
    params = json.load(sys.stdin)
    title = params["title"]
    author = params.get("author", "")
    provider = params.get("provider", "")

    query_params: dict = {"title": title}
    if author:
        query_params["author"] = author
    if provider:
        query_params["provider"] = provider

    data = abs_client.request("GET", "/api/search/books", params=query_params)
    assert isinstance(data, list)

    json.dump([curate_book(book) for book in data], sys.stdout)


main()
