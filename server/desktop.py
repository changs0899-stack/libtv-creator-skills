"""Public desktop release manifest proxy."""
from __future__ import annotations
import json, urllib.request

RELEASES_URL = "https://www.libtv.com/actions/desktop-release-manifest"


def fetch_release_manifest() -> dict:
    req = urllib.request.Request(RELEASES_URL, headers={
        "Referer": "https://www.liblib.tv/desktop", "User-Agent": "Mozilla/5.0",
    })
    with urllib.request.urlopen(req, timeout=30) as response:
        return json.loads(response.read().decode("utf-8"))
