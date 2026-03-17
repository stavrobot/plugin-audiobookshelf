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
    """List all playlists for the current user and return their key fields."""
    # list_playlists takes no parameters, but stdin must still be consumed.
    json.load(sys.stdin)

    data = abs_client.request("GET", "/api/playlists")
    assert isinstance(data, dict)

    playlists = []
    for playlist in data.get("playlists", []):
        entry: dict = {
            "id": playlist.get("id"),
            "name": playlist.get("name"),
            "itemCount": len(playlist.get("items", [])),
        }
        description = playlist.get("description")
        if description:
            entry["description"] = re.sub(r"<[^>]+>", "", description)
        playlists.append(entry)

    json.dump({"playlists": playlists}, sys.stdout)


main()
