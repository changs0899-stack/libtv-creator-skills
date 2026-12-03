"""Command line entry point.

Examples:
    python -m libtv_mcp.cli doctor
    python -m libtv_mcp.cli login
    python -m libtv_mcp.cli export-tools --out docs
    python -m libtv_mcp.cli call <tool_name> --args '{"project_id":"..."}'
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .client import DEFAULT_URL, LibTVMCPClient, MCPError
from .oauth import DEFAULT_SCOPES, METADATA_URL, _get_json, login


def _print_result(result: dict) -> None:
    if "structuredContent" in result and result["structuredContent"] is not None:
        print(json.dumps(result["structuredContent"], ensure_ascii=False, indent=2))
        return
    texts = []
    for item in result.get("content") or []:
        if item.get("type") == "text":
            texts.append(item.get("text", ""))
    if texts:
        print("\n".join(texts))
    else:
        print(json.dumps(result, ensure_ascii=False, indent=2))


def cmd_doctor(_: argparse.Namespace) -> int:
    meta = _get_json(METADATA_URL)
    print(json.dumps({
        "mcp_url": DEFAULT_URL,
        "issuer": meta.get("issuer"),
        "authorization_endpoint": meta.get("authorization_endpoint"),
        "token_endpoint": meta.get("token_endpoint"),
        "registration_endpoint": meta.get("registration_endpoint"),
        "scopes": meta.get("scopes_supported") or DEFAULT_SCOPES,
        "note": "tools/list requires an OAuth access token; generation uses your LibTV account credits/entitlements.",
    }, ensure_ascii=False, indent=2))
    return 0


def cmd_login(args: argparse.Namespace) -> int:
    login(port=args.port, open_browser=not args.no_browser)
    return 0


def _connected() -> LibTVMCPClient:
    client = LibTVMCPClient()
    if not client.token:
        raise MCPError("缺少 token。先运行：python -m libtv_mcp.cli login")
    client.initialize()
    return client


def cmd_tools(args: argparse.Namespace) -> int:
    client = _connected()
    tools = client.list_tools()
    if args.json:
        print(json.dumps(tools, ensure_ascii=False, indent=2))
    else:
        print(f"# {len(tools)} tools\n")
        for tool in tools:
            desc = (tool.get("description") or "").strip().splitlines()
            print(f"- `{tool['name']}` — {desc[0] if desc else ''}")
    client.close()
    return 0


def cmd_export_tools(args: argparse.Namespace) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    client = _connected()
    tools = client.list_tools()
    (out / "tools.json").write_text(json.dumps(tools, ensure_ascii=False, indent=2), encoding="utf-8")
    lines = [
        "# LibTV MCP 工具清单",
        "",
        f"由授权后的 `libtv-mcp export-tools` 生成，共 **{len(tools)}** 个工具。",
        "原始 JSON Schema 见 `tools.json`。",
        "",
        "> 工具是否可调用还取决于账号权限、项目状态和积分/会员权益。",
        "",
    ]
    for tool in tools:
        lines.append(f"## `{tool['name']}`")
        lines.append("")
        if tool.get("title"):
            lines.append(f"**{tool['title']}**")
            lines.append("")
        if tool.get("description"):
            lines.append(tool["description"].strip())
            lines.append("")
        schema = tool.get("inputSchema") or {}
        props = schema.get("properties") or {}
        required = set(schema.get("required") or [])
        if props:
            lines.append("| 参数 | 必填 | 类型 | 说明 |")
            lines.append("|---|---|---|---|")
            for name, spec in props.items():
                typ = spec.get("type") or spec.get("anyOf") or ""
                if isinstance(typ, (list, dict)):
                    typ = json.dumps(typ, ensure_ascii=False)
                desc = (spec.get("description") or "").replace("|", "\\|").replace("\n", " ")
                lines.append(f"| `{name}` | {'是' if name in required else '否'} | `{typ}` | {desc} |")
            lines.append("")
    (out / "TOOLS.md").write_text("\n".join(lines), encoding="utf-8")
    print(f"已导出 {len(tools)} 个工具到 {out / 'TOOLS.md'} 和 {out / 'tools.json'}")
    client.close()
    return 0


def cmd_call(args: argparse.Namespace) -> int:
    if args.args.startswith("@"):
        raw = Path(args.args[1:]).read_text(encoding="utf-8")
    else:
        raw = args.args
    try:
        arguments = json.loads(raw) if raw.strip() else {}
    except json.JSONDecodeError as e:
        raise MCPError(f"--args 不是有效 JSON：{e}") from e
    client = _connected()
    result = client.call_tool(args.name, arguments)
    _print_result(result)
    client.close()
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="libtv-mcp", description="LibTV Remote MCP client and skill exporter")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("doctor", help="show public OAuth/service metadata")
    sp.set_defaults(func=cmd_doctor)

    sp = sub.add_parser("login", help="authorize with OAuth 2.1 PKCE and save token locally")
    sp.add_argument("--port", type=int, default=8765)
    sp.add_argument("--no-browser", action="store_true")
    sp.set_defaults(func=cmd_login)

    sp = sub.add_parser("tools", help="list every MCP tool available to this account")
    sp.add_argument("--json", action="store_true")
    sp.set_defaults(func=cmd_tools)

    sp = sub.add_parser("export-tools", help="export tool names, descriptions and schemas to docs/")
    sp.add_argument("--out", default="docs")
    sp.set_defaults(func=cmd_export_tools)

    sp = sub.add_parser("call", help="call any discovered MCP tool with a JSON object")
    sp.add_argument("name")
    sp.add_argument("--args", default="{}", help="JSON object, or @path/to/args.json")
    sp.set_defaults(func=cmd_call)
    return p


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    try:
        raise SystemExit(args.func(args))
    except MCPError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
