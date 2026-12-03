# 功能还原路线图（逐步验收）

目标：把 LibTV 的公开工作流、账号内可用工具和自有实现逐层变成可复用代码。每一步都有证据与验收，不把“看到文案”当成“已经跑通”。

## Step 0 — 公开面取证（完成）

- Craft Anything 0.6.1 净室 + Deep 采集。
- 桌面/手机截图、8 个交互状态、渲染 HTML、113 个 JS chunk。
- 产出：`FEATURE-MATRIX.md`、`PUBLIC-SKILLS.md`。
- 验收：每个功能标注公开可见 / 文案可见 / 需登录 / 需积分 / 需授权。

## Step 1 — MCP 公开 metadata（完成）

- `initialize` 无 token 返回 401。
- OAuth Authorization Code + PKCE、动态注册、6 类 scope 已核实。
- 产出：`libtv_mcp/`、`scripts/public_surface_probe.py`。
- 验收：`python -m libtv_mcp.cli doctor` 正常输出。

## Step 2 — 账号授权（等待一次浏览器确认）

```bash
python -m libtv_mcp.cli login
```

- 验收：`~/.libtv/token.json` 生成，`tools` 能返回工具列表。
- 若回调未命中，确认浏览器与运行 CLI 的是同一台机器、端口 8765 未被占用。

## Step 3 — 全量工具导出（授权后立即执行）

```bash
python -m libtv_mcp.cli export-tools --out docs
```

- 产出：`docs/TOOLS.md`、`docs/tools.json`。
- 验收：工具数量、名称、描述、必填参数齐全；按 project / task / media / export / skill 分类。
- 同步 GitHub：`python scripts/sync_github.py`。

## Step 4 — 高阶工作流封装

按真实 schema 实现（名称以导出结果为准）：

```text
project.create / project.read / project.update
media.upload
task.submit / task.get / task.wait
export.create / export.get
skill.list / skill.get（若 MCP 暴露）
```

- 产出：`libtv_mcp/workflows.py`、`workflows/*.json`。
- 验收：用只读工具读取一次项目/素材；写操作先在测试项目执行。

## Step 5 — 低成本生成实测

1. 1 张角色图或 1 个分镜图。
2. 1 段 5 秒视频。
3. 1 段 15 秒音乐。
4. 1 次导出状态查询。

- 记录：模型、参数、积分、任务 ID、耗时、产物 URL、失败码。
- 验收：产物可下载，任务状态可追踪，实际消耗已记录。

## Step 6 — 技能市场与专业模块

- 登录后枚举公开 Skills、我的 Skills、学院跟练配置。
- 逐项验证 3D-BOX、ComfyUI、导演模式、剪映/PR 导出。
- 每个模块新增独立 `skills/<module>/SKILL.md`，并在矩阵更新状态。

## 同步规则

- 每次新增/修改技能或工具清单后运行：

```bash
python scripts/sync_github.py
```

- 不提交 token、Cookie、生成媒体和他人私有数据。
- `docs/TOOLS.md` 由真实 `tools/list` 生成，不手工编造。
