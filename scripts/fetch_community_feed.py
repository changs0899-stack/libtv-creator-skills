#!/usr/bin/env python3
"""Fetch public LibTV community feed pages into a browser-ready snapshot."""
from __future__ import annotations

import json
import os
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "replica" / "libtv-replica" / "community-feed.js"
API = "https://api.liblib.tv/api/community/project/template/feed/stream"
PAGES = int(os.environ.get("COMMUNITY_PAGES", "20"))


def fetch_page(page: int) -> dict:
    payload = json.dumps({"page": page, "pageSize": 20, "requestId": f"libtv-local-{page}"}).encode()
    req = urllib.request.Request(API, data=payload, method="POST", headers={
        "Content-Type": "application/json", "User-Agent": "Mozilla/5.0",
        "Referer": "https://www.liblib.tv/", "Origin": "https://www.liblib.tv",
    })
    with urllib.request.urlopen(req, timeout=90) as response:
        return json.loads(response.read().decode("utf-8"))


records = []
for page in range(1, PAGES + 1):
    data = fetch_page(page)
    items = (data.get("data") or {}).get("list") or []
    if not items:
        print("empty page", page)
        break
    for item in items:
        tags = item.get("tags") or []
        records.append({
            "title": item.get("name") or "未命名作品",
            "author": item.get("nickname") or "LibTV 创作者",
            "image": item.get("coverUrl") or "",
            "videoUrl": item.get("finalOutput") or "",
            "likes": int(item.get("likeCount") or 0),
            "summary": (item.get("description") or "")[:300],
            "publishedAt": item.get("publishAt") or item.get("createAt") or "",
            "templateUuid": item.get("templateUuid"),
            "ownerUuid": item.get("ownerUuid"),
            "tags": [tag.get("tagLabel") for tag in tags if tag.get("tagLabel")],
            "tagCodes": [tag.get("code") for tag in tags if tag.get("code")],
        })
    print("page", page, "total", len(records), flush=True)

OUT.write_text("window.LIBTV_COMMUNITY_FEED = " + json.dumps(records, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
print("saved", len(records), "to", OUT)
