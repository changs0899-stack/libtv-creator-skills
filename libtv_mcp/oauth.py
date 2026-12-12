"""OAuth 2.1 Authorization Code + PKCE flow for the LibTV MCP gateway."""
from __future__ import annotations

import base64
import hashlib
import json
import secrets
import threading
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from typing import Any

from .client import DEFAULT_URL, MCPError, save_token

METADATA_URL = "https://mcp.liblib.tv/.well-known/oauth-authorization-server"
RESOURCE_METADATA_URL = "https://mcp.liblib.tv/.well-known/oauth-protected-resource"
DEFAULT_SCOPES = [
    "libtv:account:read",
    "libtv:project:read",
    "libtv:project:write",
    "libtv:media:write",
    "libtv:task:write",
    "libtv:export:write",
]


def _get_json(url: str) -> dict[str, Any]:
    req = urllib.request.Request(url, headers={"User-Agent": "beymo-creator-skills/0.1"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def _post_form(url: str, data: dict[str, str]) -> dict[str, Any]:
    body = urllib.parse.urlencode(data).encode("utf-8")
    req = urllib.request.Request(url, data=body, method="POST", headers={
        "Content-Type": "application/x-www-form-urlencoded",
        "Accept": "application/json",
        "User-Agent": "beymo-creator-skills/0.1",
    })
    try:
        with urllib.request.urlopen(req, timeout=45) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:  # type: ignore[name-defined]
        detail = e.read().decode("utf-8", "replace")[:1500]
        raise MCPError(f"OAuth token endpoint HTTP {e.code}: {detail}") from e


def b64url(raw: bytes) -> str:
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


class CallbackHandler(BaseHTTPRequestHandler):
    server_version = "LibTVCallback/0.1"

    def do_GET(self) -> None:  # noqa: N802
        parsed = urllib.parse.urlparse(self.path)
        params = urllib.parse.parse_qs(parsed.query)
        self.server.callback_params = {k: v[0] for k, v in params.items()}  # type: ignore[attr-defined]
        html = "<html><body style='font-family:sans-serif;background:#111;color:#eee;padding:48px'>"
        if "code" in params:
            html += "<h2>LibTV 授权完成</h2><p>可以回到终端继续。</p>"
        else:
            html += "<h2>未收到授权码</h2><p>请回到终端查看错误。</p>"
        html += "</body></html>"
        payload = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt: str, *args: Any) -> None:
        return


def login(port: int = 8765, open_browser: bool = True, scopes: list[str] | None = None) -> dict[str, Any]:
    metadata = _get_json(METADATA_URL)
    scopes = scopes or DEFAULT_SCOPES
    redirect_uri = f"http://127.0.0.1:{port}/callback"

    # Dynamic Client Registration is supported by the published metadata.
    registration_endpoint = metadata.get("registration_endpoint")
    client_id: str | None = None
    if registration_endpoint:
        reg_body = {
            "client_name": "LibTV Creator Skills",
            "redirect_uris": [redirect_uri],
            "grant_types": ["authorization_code", "refresh_token"],
            "response_types": ["code"],
            "token_endpoint_auth_method": "none",
            "scope": " ".join(scopes),
        }
        req = urllib.request.Request(
            registration_endpoint, data=json.dumps(reg_body).encode("utf-8"),
            method="POST", headers={"Content-Type": "application/json", "Accept": "application/json"},
        )
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                reg = json.loads(r.read().decode("utf-8"))
            client_id = reg.get("client_id")
        except Exception:
            client_id = None
    if not client_id:
        raise MCPError(
            "动态客户端注册未成功。请把回调地址 " + redirect_uri +
            " 注册为 LibTV OAuth 客户端，然后通过 LIBTV_CLIENT_ID 提供 client_id。"
        )

    verifier = b64url(secrets.token_bytes(64))
    challenge = b64url(hashlib.sha256(verifier.encode("ascii")).digest())
    state = secrets.token_urlsafe(24)
    auth_params = {
        "response_type": "code",
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": " ".join(scopes),
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "resource": DEFAULT_URL,
    }
    auth_url = metadata["authorization_endpoint"] + "?" + urllib.parse.urlencode(auth_params)

    server = HTTPServer(("127.0.0.1", port), CallbackHandler)
    server.callback_params = {}  # type: ignore[attr-defined]
    print("打开以下链接完成 LibTV 授权：", flush=True)
    print(auth_url, flush=True)
    if open_browser:
        threading.Timer(0.4, lambda: webbrowser.open(auth_url)).start()
    print(f"等待回调 {redirect_uri} ...")
    server.handle_request()
    params = server.callback_params  # type: ignore[attr-defined]
    server.server_close()
    if params.get("error"):
        raise MCPError(f"授权失败：{params.get('error')} {params.get('error_description', '')}")
    if not params.get("code"):
        raise MCPError("回调中没有 code")
    if params.get("state") != state:
        raise MCPError("OAuth state 不匹配")

    token = _post_form(metadata["token_endpoint"], {
        "grant_type": "authorization_code",
        "client_id": client_id,
        "code": params["code"],
        "redirect_uri": redirect_uri,
        "code_verifier": verifier,
        "resource": DEFAULT_URL,
    })
    if "access_token" not in token:
        raise MCPError("token 响应缺少 access_token")
    save_token(token)
    print(f"授权成功，token 已保存到 {Path.home() / '.libtv' / 'token.json'}")
    return token
