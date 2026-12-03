# 已核实能力与边界

探测时间：2026-12-03。

## 已通过公开端点核实

- MCP 地址：`https://mcp.liblib.tv/mcp`
- 未携带 Bearer token 的 `initialize` 返回 `401 invalid_token / Authentication required`。
- OAuth 授权服务器支持 Authorization Code + PKCE（S256）、refresh token 和动态客户端注册。
- 公开 metadata 中的权限：
  - `libtv:account:read`
  - `libtv:project:read`
  - `libtv:project:write`
  - `libtv:media:write`
  - `libtv:task:write`
  - `libtv:export:write`
- 服务文档端点：`https://mcp.liblib.tv/docs`，返回服务名 `libtv-remote-mcp-gateway`、版本 `0.1.0` 和端点信息。

## 授权后才能取得

- `tools/list` 的完整工具名、描述与 JSON Schema。
- 每个工具的实际参数、项目 ID 格式、任务状态查询方式和导出流程。
- 当前账号可用的模型、额度、会员权益和并发限制。

本仓库的 `export-tools` 会在授权后把这些信息写入 `docs/TOOLS.md` 与 `docs/tools.json`，不凭空编造工具名。

## 费用与“全功能”说明

MCP 是账号操作与生成接口，不是免费生成通道。OAuth 授权只代表以你的身份访问；提交图片、视频、音乐等生成任务时，仍按 LibTV 当前账号的积分、会员、模型和活动规则计费。

本仓库是自行编写的客户端、工作流和提示词集合，不是 LibTV 官方实现，也不包含平台全部前端代码、私有技能或绕过认证/计费的机制。平台上的用户 Skill 与 MCP 工具是两类资源：前者是 Markdown/工作流，后者是授权后可调用的接口。

## 授权后的第一条命令

```bash
python -m libtv_mcp.cli login
python -m libtv_mcp.cli export-tools --out docs
```

然后查看 `docs/TOOLS.md`，用通用调用器执行任意已发现工具：

```bash
python -m libtv_mcp.cli call TOOL_NAME --args @examples/args.json
```
