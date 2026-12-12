"""Minimal MCP Streamable-HTTP client for the LibTV remote gateway.

No third-party dependencies. Tokens are read from LIBTV_ACCESS_TOKEN or the
local token store created by `python -m libtv_mcp.cli login`.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

DEFAULT_URL = "https://mcp.liblib.tv/mcp"
TOKEN_FILE = Path.home() / ".libtv" / "token.json"


class MCPError(RuntimeError):
    pass


def load_token() -> str | None:
    env = os.environ.get("LIBTV_ACCESS_TOKEN")
    if env:
        return env.strip()
    if TOKEN_FILE.exists():
        data = json.loads(TOKEN_FILE.read_text(encoding="utf-8"))
        return (data.get("access_token") or "").strip() or None
    return None


def save_token(data: dict[str, Any]) -> None:
    TOKEN_FILE.parent.mkdir(parents=True, exist_ok=True)
    now = int(time.time())
    record = dict(data)
    if record.get("expires_in"):
        record["expires_at"] = now + int(record["expires_in"]) - 60
    TOKEN_FILE.write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")


class LibTVMCPClient:
    def __init__(self, token: str | None = None, url: str = DEFAULT_URL, timeout: int = 120):
        self.url = url.rstrip("/")
        self.token = token or load_token()
        self.timeout = timeout
        self.session_id: str | None = None
        self.request_id = 0
        self.server_info: dict[str, Any] | None = None

    def _post(self, payload: dict[str, Any], expect_response: bool = True) -> tuple[dict[str, Any] | None, dict[str, str]]:
        headers = {
            "Content-Type": "application/json",
            "Accept": "application/json, text/event-stream",
            "User-Agent": "beymo-creator-skills/0.1",
        }
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if self.session_id:
            headers["Mcp-Session-Id"] = self.session_id
        req = urllib.request.Request(
            self.url, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
            method="POST", headers=headers,
        )
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                body = resp.read().decode("utf-8", "replace")
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                status = resp.status
        except urllib.error.HTTPError as e:
            detail = e.read().decode("utf-8", "replace")[:2000]
            raise MCPError(f"HTTP {e.code}: {detail}") from e

        sid = resp_headers.get("mcp-session-id")
        if sid:
            self.session_id = sid
        if not expect_response or status == 202 or not body.strip():
            return None, resp_headers

        content_type = resp_headers.get("content-type", "")
        messages: list[dict[str, Any]] = []
        if "text/event-stream" in content_type:
            data_lines: list[str] = []
            for line in body.splitlines():
                if line.startswith("data:"):
                    data_lines.append(line[5:].strip())
                elif not line.strip() and data_lines:
                    self._parse_sse_data("\n".join(data_lines), messages)
                    data_lines = []
            if data_lines:
                self._parse_sse_data("\n".join(data_lines), messages)
        else:
            try:
                messages.append(json.loads(body))
            except json.JSONDecodeError as e:
                raise MCPError(f"Non-JSON response: {body[:500]}") from e

        target_id = payload.get("id")
        for msg in reversed(messages):
            if msg.get("id") == target_id and ("result" in msg or "error" in msg):
                return msg, resp_headers
        if messages:
            return messages[-1], resp_headers
        raise MCPError("MCP gateway returned no response message")

    @staticmethod
    def _parse_sse_data(data: str, messages: list[dict[str, Any]]) -> None:
        try:
            value = json.loads(data)
            if isinstance(value, dict):
                messages.append(value)
        except json.JSONDecodeError:
            pass

    def request(self, method: str, params: dict[str, Any] | None = None) -> dict[str, Any]:
        self.request_id += 1
        msg, _ = self._post({
            "jsonrpc": "2.0", "id": self.request_id,
            "method": method, "params": params or {},
        })
        assert msg is not None
        if "error" in msg:
            raise MCPError(json.dumps(msg["error"], ensure_ascii=False))
        return msg.get("result", {})

    def initialize(self) -> dict[str, Any]:
        result = self.request("initialize", {
            "protocolVersion": "2025-06-18",
            "capabilities": {},
            "clientInfo": {"name": "beymo-creator-skills", "version": "0.1.0"},
        })
        self.server_info = result.get("serverInfo")
        # notifications/initialized has no id and no response body.
        try:
            self._post({"jsonrpc": "2.0", "method": "notifications/initialized", "params": {}}, expect_response=False)
        except MCPError:
            pass
        return result

    def list_tools(self) -> list[dict[str, Any]]:
        tools: list[dict[str, Any]] = []
        cursor: str | None = None
        while True:
            params = {"cursor": cursor} if cursor else {}
            result = self.request("tools/list", params)
            tools.extend(result.get("tools") or [])
            cursor = result.get("nextCursor")
            if not cursor:
                break
        return tools

    def call_tool(self, name: str, arguments: dict[str, Any] | None = None) -> dict[str, Any]:
        return self.request("tools/call", {"name": name, "arguments": arguments or {}})

    def close(self) -> None:
        # Streamable HTTP servers may support DELETE for session termination.
        if not self.session_id or not self.token:
            return
        headers = {
            "Authorization": f"Bearer {self.token}",
            "Mcp-Session-Id": self.session_id,
            "User-Agent": "beymo-creator-skills/0.1",
        }
        req = urllib.request.Request(self.url, method="DELETE", headers=headers)
        try:
            urllib.request.urlopen(req, timeout=15).read()
        except Exception:
            pass
