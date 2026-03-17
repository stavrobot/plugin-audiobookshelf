#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys

sys.path.insert(0, "..")
import abs_client


def main() -> None:
    """List all libraries and return their key fields."""
    # list_libraries takes no parameters, but stdin must still be consumed.
    json.load(sys.stdin)

    data = abs_client.request("GET", "/api/libraries")
    assert isinstance(data, dict)

    libraries = [
        {
            "id": lib.get("id"),
            "name": lib.get("name"),
            "mediaType": lib.get("mediaType"),
        }
        for lib in data.get("libraries", [])
    ]

    json.dump({"libraries": libraries}, sys.stdout)


main()
