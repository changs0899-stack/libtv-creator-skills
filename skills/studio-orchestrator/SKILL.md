---
name: studio-orchestrator
description: 把 OpenMontage Drama Studio、AI Video Production Editor、ChatCut、JJYB 与统一项目 JSON 组织成一体化 AI 影视工作台，负责选型、阶段编排、数据交换、连续性检查和剪辑导出。用户提到合并这些项目、搭建 LibTV 式工作台、统一短剧/广告/MTV 生产流程或选择剪辑导出模块时使用。
---

# Studio Orchestrator

## 做什么

用一套统一项目契约串联多个开源工具，覆盖：剧本 → 导演/选角 → 角色/场景/道具 → 分镜 → 生成 → 连续性/重拍 → 剪辑/声音/调色 → 交付。

## 组件分工

- **OpenMontage Drama Studio**：LibTV 式 Web 产品主干，适合七阶段短剧、Skill 市场、无限画布、资产和任务队列。
- **AI Video Production Editor**：专业制作引擎，适合导演阐述、分镜、连续性检查、重拍、3D previs、调色、ComfyUI 与本地模型。
- **ChatCut**：字幕、口播剪辑、动态图形和 Premiere/DaVinci 时间线导出。
- **JJYB**：原创解说、混剪卡点、多引擎 TTS、音画同步和剪映草稿；其许可为个人使用许可，商业集成需书面授权。
- **OpenMontageInc/OpenMontage**：Agent pipeline、质量门、预算控制和审计参考。

## 怎么做

1. 明确部署形态：Web 自部署、Electron 本地、或两者并行。
2. 选择主干：中文短剧/Skill 市场优先 OpenMontage；本地专业电影感流程优先 AI Video Production Editor。
3. 所有交换数据先落到 `studio/project.schema.json`：角色、场景、道具、镜头、资产、任务、时间线、导出配方。
4. 上游应用保持独立目录与许可证；通过 MCP、REST、CLI、文件导入导出连接，不做无边界的大合并。
5. 先打通一个 4 镜项目的往返：用 `studio.cli export-ai-editor` 生成 version 2 项目目录，再通过 AI Editor 本地 REST 调用 `project_open`、`project_get_overview`、`project_open_phase`。运行时连接信息在 `~/.ai-video-production-editor/studio-connect.json`，`GET /api/health` 可检查服务，`POST /api/tools/<name>` 调用工具。随后再生成 1 张图和 1 段视频 → 时间线 → 一种导出配方。
6. 再接入 Provider：文本、图像、视频、TTS、音乐分别定义接口；每个任务记录模型、参数、成本、任务 ID 和产物。
7. 每个镜头做连续性检查：角色脸/服装、场景结构、道具、视线与轴线；不通过则进入重拍队列。
8. 最后接剪辑导出：本地 FFmpeg、剪映草稿、Premiere XML 或 ChatCut；导出前核对时长、字幕、音轨和分辨率。

## 产出

- `project.json` 统一项目；
- 组件选择与部署计划；
- 分镜/资产/生成任务清单；
- 连续性检查与重拍记录；
- 时间线和导出包；
- 技能调用记录与成本。

## 检查点

- 不复制上游代码后删除版权与许可声明。
- AGPL/GPL 组件的修改与网络服务义务按其许可证执行；JJYB 的商业限制单独确认。
- 付费生成前先单镜试跑并记录成本。
- 新增 Provider 或导出器时，用同一项目做往返测试，避免各工具数据互相孤立。
