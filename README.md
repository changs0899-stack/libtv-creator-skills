# LibTV Creator Skills

自己的 AI 短视频 / AI 歌曲工作流与 LibTV Remote MCP 客户端。

包含：

- 零依赖 Python MCP 客户端（Streamable HTTP、SSE、session、分页、`tools/call`）。
- OAuth 2.1 Authorization Code + PKCE 登录与本地 token 保存。
- 授权后一键导出账号可见的**全部 MCP 工具**为 `docs/TOOLS.md` + `docs/tools.json`。
- 通用 `call` 命令，可调用导出的任意工具。
- `skills/ai-video`：剧本 → 资产 → 分镜 → 分镜图 → 视频 → 声音 → 剪辑完整技能。
- `skills/ai-song`：作词、曲风提示词、Suno/LibTV 生成、短片裁切与混音技能。
- `skills/libtv-recon`：公开面取证、MCP 工具导出、功能矩阵与 GitHub 同步技能。
- `examples/door-behind`：15 秒悬疑短片《门在身后》的剧本、分镜 CSV/SRT、逐镜提示词和歌词。
- `docs/FEATURE-MATRIX.md`：已识别功能与验证状态；`docs/PUBLIC-SKILLS.md`：公开 Skill 线索；
  `docs/RECON-ROADMAP.md`：逐步还原路线图。

> 这是个人创作工具包，不是 LibTV 官方项目，也不是“全部功能的免费复刻”。
> MCP 授权与生成额度属于你的 LibTV 账号；视频、图片、音乐等任务按账号当前规则消耗积分/会员。
> 未授权时 `tools/list` 返回 401，因此完整工具清单需要登录后导出，仓库不编造工具名。

## 已核实的服务信息

- MCP：`https://mcp.liblib.tv/mcp`
- OAuth metadata：`https://mcp.liblib.tv/.well-known/oauth-authorization-server`
- 权限：`account:read`、`project:read`、`project:write`、`media:write`、`task:write`、`export:write`
- 详见 [docs/CAPABILITIES.md](docs/CAPABILITIES.md)。

## 快速开始

需要 Python 3.10+，无需第三方依赖。

```bash
cd libtv-creator-skills

# 查看公开 OAuth / 服务信息
python -m libtv_mcp.cli doctor

# 浏览器登录并授权；token 保存到 ~/.libtv/token.json
python -m libtv_mcp.cli login

# 列出当前账号可用的全部工具
python -m libtv_mcp.cli tools

# 导出全部工具的名称、说明、参数 Schema
python -m libtv_mcp.cli export-tools --out docs

# 调用任意已发现工具（参数必须是 JSON 对象）
python -m libtv_mcp.cli call TOOL_NAME --args '{"project_id":"YOUR_PROJECT_ID"}'

# 或从文件读取参数
python -m libtv_mcp.cli call TOOL_NAME --args @examples/args.json
```

也可以安装为命令：

```bash
python -m pip install -e .
libtv-mcp doctor
libtv-mcp login
libtv-mcp export-tools
```

### 在代码中调用

```python
from libtv_mcp import LibTVMCPClient

client = LibTVMCPClient()
client.initialize()
tools = client.list_tools()
result = client.call_tool("TOOL_NAME", {"key": "value"})
print(result)
client.close()
```

也可以通过环境变量提供 token：

```bash
export LIBTV_ACCESS_TOKEN="..."
```

Windows PowerShell：

```powershell
$env:LIBTV_ACCESS_TOKEN = "..."
```

不要把 token 写进仓库、截图或提交记录。

## 做一条 AI 短片

阅读 [skills/ai-video/SKILL.md](skills/ai-video/SKILL.md)，或直接把目录放进 Agent 的技能目录：

```text
.dsh/skills/libtv-ai-video/
```

工作顺序：

```text
定规格 → 剧本 → 角色/场景/道具 → 分镜表 → 合成提示词
→ 先试 1–2 镜 → 批量分镜图 → 批量视频 → 声音 → 字幕剪辑 → 导出
```

示例项目：[examples/door-behind](examples/door-behind/)。

## 做一首 AI 歌曲

阅读 [skills/ai-song/SKILL.md](skills/ai-song/SKILL.md)，把歌词和风格提示词提交到 Suno 或 LibTV 音频生成，再按短片时长裁切。默认模板包含主歌、预副歌、副歌和 Outro，以及旁白版混音建议。

## 把“全部工具”变成自己的文档

OAuth 登录后执行：

```bash
python -m libtv_mcp.cli export-tools --out docs
```

生成的 `docs/TOOLS.md` 会列出每个工具的：

- 名称与标题；
- 官方描述；
- 参数表格（是否必填、类型、说明）；
- 完整 JSON Schema（`docs/tools.json`）。

之后可以把常用工具封装成更高层的命令，例如 `create_project`、`submit_video_task`、`wait_for_task`、`export_video`。这些封装应基于真实 Schema 编写，避免猜测参数。

## 目录

```text
libtv_mcp/            # MCP/OAuth 客户端与 CLI
skills/ai-video/      # 视频技能 + 分镜/提示词参考
skills/ai-song/       # 歌曲技能
examples/door-behind/ # 完整示例文本
docs/                 # 能力核实、Skill 模板；授权后生成 TOOLS.md
```

## 安全与费用

- OAuth 使用 PKCE、state 校验和本地随机回调端口。
- token 只保存在本机 `~/.libtv/token.json`；仓库 `.gitignore` 已排除常见密钥文件。
- 写操作（修改项目、提交生成、上传素材）会影响你的账号并可能产生积分消耗；执行前先核对参数。
- 批量生成前先试一个镜头/一首片段，确认风格与参数后再扩大任务。

## License

MIT
