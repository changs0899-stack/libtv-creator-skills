#!/usr/bin/env python3
"""Snapshot the public LibTV desktop release manifest for static Pages."""
from __future__ import annotations
import json, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "replica" / "libtv-replica" / "desktop-releases.js"
URL = "https://www.libtv.com/actions/desktop-release-manifest"

req = urllib.request.Request(URL, headers={
    "Referer": "https://www.liblib.tv/desktop", "User-Agent": "Mozilla/5.0",
})
with urllib.request.urlopen(req, timeout=45) as response:
    manifest = json.loads(response.read().decode("utf-8"))
OUT.write_text("window.LIBTV_DESKTOP_RELEASES = " + json.dumps(manifest, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
print("saved", OUT, "targets", len(manifest.get("targets", [])))
