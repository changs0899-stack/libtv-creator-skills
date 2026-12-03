"""Local REST client for the running AI Video Production Editor.

Connection details and the rotating token are read from
~/.ai-video-production-editor/studio-connect.json and never printed.
"""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

CONNECT_FILE = Path.home() / ".ai-video-production-editor" / "studio-connect.json"


class AIEditorError(RuntimeError):
    pass


class AIEditorClient:
    def __init__(self) -> None:
        if not CONNECT_FILE.exists():
            raise AIEditorError(f"connection file not found: {CONNECT_FILE}")
        data = json.loads(CONNECT_FILE.read_text(encoding="utf-8"))
        self.api_url = data.get("apiUrl") or data["mcpUrl"].rsplit("/mcp", 1)[0] + "/api"
        self.token = data.get("token") or ""

    def _request(self, method: str, path: str, payload: dict | None = None) -> Any:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Content-Type": "application/json",
            "Accept": "application/json",
        }
        req = urllib.request.Request(self.api_url.rstrip("/") + path, data=body, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                raw = r.read().decode("utf-8", "replace")
                if not raw.strip():
                    return None
                try:
                    return json.loads(raw)
                except json.JSONDecodeError:
                    return raw
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:3000]
            raise AIEditorError(f"HTTP {e.code}: {detail}") from e

    def health(self) -> Any:
        # Health is public; no token needed.
        req = urllib.request.Request(self.api_url.rstrip("/") + "/health", headers={"Accept": "application/json"})
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read().decode("utf-8"))

    def list_tools(self) -> Any:
        return self._request("GET", "/tools")

    def call(self, name: str, arguments: dict[str, Any] | None = None) -> Any:
        return self._request("POST", f"/tools/{name}", arguments or {})


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(prog="ai-editor-client")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("health")
    sp = sub.add_parser("tools")
    sp.add_argument("--filter", default="")
    sp.add_argument("--json", action="store_true")
    sp = sub.add_parser("call")
    sp.add_argument("name")
    sp.add_argument("--args", default="{}")
    args = ap.parse_args()

    client = AIEditorClient()
    if args.command == "health":
        print(json.dumps(client.health(), ensure_ascii=False, indent=2))
    elif args.command == "tools":
        result = client.list_tools()
        if args.json:
            print(json.dumps(result, ensure_ascii=False, indent=2))
        else:
            tools = result if isinstance(result, list) else result.get("tools", [])
            for tool in tools:
                name = tool.get("name", "") if isinstance(tool, dict) else str(tool)
                if args.filter in name:
                    print(name)
    else:
        payload = json.loads(Path(args.args[1:]).read_text(encoding="utf-8")) if args.args.startswith("@") else json.loads(args.args)
        result = client.call(args.name, payload)
        print(json.dumps(result, ensure_ascii=False, indent=2) if not isinstance(result, str) else result)


if __name__ == "__main__":
    main()
