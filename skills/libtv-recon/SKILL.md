---
name: libtv-recon
description: 对 LibTV 或类似 Web 创作平台做可复现的功能盘点与证据归档：公开路由、前端文案、MCP metadata、OAuth 工具导出、功能矩阵和 GitHub 同步。用户提到拆解 LibTV、发现隐藏功能、枚举 MCP 工具、整理 Skills、同步功能还原进度时使用。
---

# LibTV 功能盘点与还原

## 输入

目标 URL、研究范围（公开页面 / 登录账号 / 已授权 MCP）、输出目录。默认目标为 `https://www.liblib.tv/` 与 `https://mcp.liblib.tv/mcp`。

## 步骤

1. **保存公开证据**：页面截图、渲染 HTML、可见文本、脚本清单、请求域名；记录时间与版本。
2. **扫描公开资产**：提取路由、技能 key、模板 ID、功能词条、feature flag。字符串扫描只作为线索，不把 `/v4/*` 等主站路由直接当成生成 API。
3. **探测 MCP 公开 metadata**：读取 OAuth protected-resource / authorization-server / docs；无 token 的 initialize 只记录 401 与 `WWW-Authenticate`，不尝试绕过。
4. **授权后导出工具**：`libtv-mcp login` → `libtv-mcp export-tools`，以真实 `tools/list` 为准。
5. **只沉淀可复用技能**：把公开工作流写成 `skills/<name>/SKILL.md`；研究流水账、状态表和临时证据留在本地，不提交到技能仓库。
6. **优先实现主链路**：项目读取 → 素材上传 → 任务提交/查询 → 导出；先只读、后写入、再付费生成。
7. **同步仓库**：更新技能索引与 README，运行 `scripts/sync_github.py`。

## 输出

- 新的或更新后的 `skills/<name>/SKILL.md` 与模板；
- 授权后的工具 Schema（保存在本地或按需提交）；
- 可复现脚本和提交到 GitHub 的技能变更。

## 检查点

- 不把 i18n 文案当成已可用功能。
- 不把他人私有、付费或未公开技能正文当作公开资产。
- 不提交 token、Cookie、 Authorization 头或个人数据。
- 任何批量/高清生成前先单任务试跑并记录积分消耗。
