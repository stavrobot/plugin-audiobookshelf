#!/usr/bin/env -S uv run
# /// script
# dependencies = []
# ///

import json
import sys
import urllib.error
import urllib.request

sys.path.insert(0, "..")
import abs_client


def main() -> None:
    """Update media progress for a library item or podcast episode."""
    params = json.load(sys.stdin)
    item_id = params["item_id"]
    episode_id = params.get("episode_id")

    path = f"/api/me/progress/{item_id}"
    if episode_id:
        path = f"{path}/{episode_id}"

    body: dict = {}
    if "is_finished" in params:
        body["isFinished"] = params["is_finished"]
    if "current_time" in params:
        body["currentTime"] = params["current_time"]

    config = abs_client.load_config()
    server_url = config["server_url"].rstrip("/")
    api_token = config["api_token"]

    url = f"{server_url}{path}"
    encoded_body = json.dumps(body).encode()
    headers = {
        "Authorization": f"Bearer {api_token}",
        "Content-Type": "application/json",
    }

    req = urllib.request.Request(url, data=encoded_body, headers=headers, method="PATCH")

    try:
        with urllib.request.urlopen(req):
            # The API returns 200 with an empty body on success, so we do not
            # attempt to parse the response.
            pass
    except urllib.error.HTTPError as error:
        error_body = error.read().decode(errors="replace")
        print(
            f"Audiobookshelf API error: PATCH {path} returned HTTP {error.code}.\n"
            f"Response: {error_body}",
            file=sys.stderr,
        )
        sys.exit(1)
    except urllib.error.URLError as error:
        print(
            f"Audiobookshelf connection error: could not reach {server_url}.\n"
            f"Reason: {error.reason}",
            file=sys.stderr,
        )
        sys.exit(1)

    json.dump({"success": True}, sys.stdout)


main()
