#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client


def main() -> None:
    """Create a new playlist in the given library and return its id and name."""
    params = json.load(sys.stdin)
    library_id = params["library_id"]
    name = params["name"]

    data = abs_client.request(
        "POST",
        "/api/playlists",
        json_body={"libraryId": library_id, "name": name},
    )
    assert isinstance(data, dict)

    json.dump({"id": data.get("id"), "name": data.get("name")}, sys.stdout)


main()
