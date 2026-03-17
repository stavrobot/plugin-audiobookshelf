"""Shared helper for Audiobookshelf plugin tools.

Tools import this module via:
    import sys
    sys.path.insert(0, "..")
    import abs_client

The working directory when a tool runs is its own subdirectory, so config.json
and this module are both one level up.
"""

import json
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def load_config() -> dict:
    """Read ../config.json relative to CWD and return the parsed dict."""
    return json.loads(Path("../config.json").read_text())


def request(
    method: str,
    path: str,
    params: dict | None = None,
    json_body: dict | None = None,
) -> dict | list:
    """Make an authenticated HTTP request to the Audiobookshelf server.

    Args:
        method: HTTP method (e.g. "GET", "PATCH").
        path: API path starting with "/" (e.g. "/api/libraries").
        params: Optional query string parameters.
        json_body: Optional request body, serialised as JSON.

    Returns:
        Parsed JSON response as a dict or list, depending on the endpoint.

    Exits with code 1 on non-2xx responses, writing a descriptive message to
    stderr so the tool runner surfaces it as an error.
    """
    config = load_config()
    server_url = config["server_url"].rstrip("/")
    api_token = config["api_token"]

    url = f"{server_url}{path}"
    if params:
        url = f"{url}?{urllib.parse.urlencode(params)}"

    body: bytes | None = None
    headers: dict[str, str] = {"Authorization": f"Bearer {api_token}"}

    if json_body is not None:
        body = json.dumps(json_body).encode()
        headers["Content-Type"] = "application/json"

    req = urllib.request.Request(url, data=body, headers=headers, method=method)

    try:
        with urllib.request.urlopen(req) as response:
            return json.loads(response.read())
    except urllib.error.HTTPError as error:
        error_body = error.read().decode(errors="replace")
        print(
            f"Audiobookshelf API error: {method} {path} returned HTTP {error.code}.\n"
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
