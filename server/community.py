"""Public LibTV community feed proxy (no account token)."""
from __future__ import annotations

import json
import urllib.request

FEED_API = "https://api.liblib.tv/api/community/project/template/feed/stream"


def fetch_feed_page(page: int = 1, page_size: int = 20) -> dict:
    page = max(1, min(page, 500))
    page_size = max(1, min(page_size, 50))
    payload = json.dumps({"page": page, "pageSize": page_size, "requestId": f"libtv-local-{page}"}).encode("utf-8")
    req = urllib.request.Request(FEED_API, data=payload, method="POST", headers={
        "Content-Type": "application/json", "Accept": "application/json",
        "User-Agent": "Mozilla/5.0", "Referer": "https://www.liblib.tv/",
        "Origin": "https://www.liblib.tv",
    })
    with urllib.request.urlopen(req, timeout=45) as response:
        data = json.loads(response.read().decode("utf-8"))
    items = (data.get("data") or {}).get("list") or []
    return {"page": page, "pageSize": page_size, "items": items}
