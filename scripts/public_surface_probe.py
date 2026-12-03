#!/usr/bin/env python3
"""Probe only public LibTV endpoints and save a reproducible capability snapshot.

No credentials, no bypass attempts: an unauthenticated initialize is expected
to return 401 until the operator completes OAuth.
"""
from __future__ import annotations

import argparse
import json
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path


def fetch(url: str, method: str = "GET", payload: dict | None = None) -> dict:
    data = json.dumps(payload).encode() if payload is not None else None
    headers = {"User-Agent": "libtv-creator-skills/public-probe", "Accept": "application/json, text/event-stream"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=40) as r:
            body = r.read().decode("utf-8", "replace")[:20000]
            return {"status": r.status, "headers": {k.lower(): v for k, v in r.headers.items()
                    if k.lower() in ("content-type", "www-authenticate", "server")}, "body": body}
    except urllib.error.HTTPError as e:
        return {"status": e.code, "headers": {k.lower(): v for k, v in e.headers.items()
                if k.lower() in ("content-type", "www-authenticate", "server")},
                "body": e.read().decode("utf-8", "replace")[:4000]}
    except Exception as e:
        return {"error": repr(e)}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--web", default="https://www.liblib.tv")
    ap.add_argument("--mcp", default="https://mcp.liblib.tv")
    ap.add_argument("--out", default="docs/public-surface.json")
    args = ap.parse_args()

    result = {"captured_at": datetime.now(timezone.utc).isoformat(), "checks": {}}
    for path in ("/.well-known/oauth-protected-resource", "/.well-known/oauth-authorization-server", "/docs", "/health"):
        result["checks"][args.mcp + path] = fetch(args.mcp + path)
    result["checks"][args.mcp + "/mcp (unauthenticated initialize)"] = fetch(
        args.mcp + "/mcp", "POST", {
            "jsonrpc": "2.0", "id": 1, "method": "initialize",
            "params": {"protocolVersion": "2025-06-18", "capabilities": {},
                       "clientInfo": {"name": "public-surface-probe", "version": "1.0"}},
        })
    for path in ("/", "/skill", "/skills", "/academy", "/mcp"):
        result["checks"][args.web + path] = fetch(args.web + path)

    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"saved {out} with {len(result['checks'])} checks")
    for url, r in result["checks"].items():
        print(f"{r.get('status', 'ERR'):>4}  {url}")


if __name__ == "__main__":
    main()
