# Creator Skills Agent

## 公开演示

- LibTV 复刻与公开内容：<https://changs0899-stack.github.io/libtv-creator-skills/>
- 一体化制作台 Framecraft Studio：<https://changs0899-stack.github.io/libtv-creator-skills/libtv-studio/index.html>
- 复刻源码目录：[`replica/libtv-replica`](replica/libtv-replica/)

GitHub Pages 提供静态浏览、学院进度、浏览器项目/资产和技能导入。SQLite、任务队列、TTS、Seed-VC、订单和完整备份需运行 `python -m server.app` 与 `python -m server.worker --loop`，或使用 Docker。

可复用的 AI 视频 / AI 歌曲技能集合，以及一个离线运行的技能路由器和项目脚手架。

## 技能（16）

每个技能都在 `skills/<name>/SKILL.md`，可直接放入 DSH / 通用 Agent 的技能目录。

| 类别 | 技能 |
|---|---|
| 视频生产 | `libtv-ai-video`、`storyboard-prompt-builder`、`batch-storyboard-video`、`canvas-node-workflow` |
| 角色与镜头 | `character-design-sheet`、`character-styling`、`continuity-refilm`、`previs-3d-camera` |
| 后期与音频 | `video-enhance`、`audio-voice-clone`、`smart-editing-subtitles`、`libtv-ai-song` |
| 本地化与编排 | `thai-music-localization`、`studio-orchestrator` |
| 研究与元技能 | `libtv-recon`、`skill-creator` |

运行 `python scripts/build_skill_catalog.py` 可重新生成前端技能目录。

## Agent：统一调度这些技能

需要 Python 3.10+，无第三方依赖。

```bash
# 列出所有技能
python -m agent.cli skills

# 看一句话需求会调用哪些技能
python -m agent.cli route "做一个30秒短剧，并写一首主题曲"

# 创建视频项目骨架（简报、执行计划、分镜 CSV、生成清单）
python -m agent.cli new video my-film --idea "雨夜女孩捡到发光钥匙"

# 创建歌曲项目骨架（歌词结构、风格提示词、执行计划）
python -m agent.cli new song my-song --theme "门在身后"
```

默认输出到 `projects/<项目名>/`，也可以用 `--out` 指定目录。

安装为命令后使用：

```bash
python -m pip install -e .
creator-agent skills
creator-agent new video demo --idea "产品广告"
```

当前 Agent 负责意图路由、技能排序和项目文件生成；后续可接入 LLM 规划器和任意图像/视频/音乐生成后端，技能格式保持不变。

## 示例

`examples/door-behind/` 包含《门在身后》的剧本、分镜 CSV/SRT、逐镜提示词和歌词，可直接复制到新项目。

## 一体化影视工作台

`studio/` 提供统一项目 JSON Schema 与组件选择器，把多个上游项目连接起来：

```bash
# 查看候选组件与许可证
python -m studio.cli components

# 生成 LibTV 式组合方案：OpenMontage 产品外壳 + AI Editor 制作引擎
python -m studio.cli plan --goal libtv-like --out studio-plan.json

# 初始化一个统一项目（4 个镜头）
python -m studio.cli init-project "我的短片" --format short_drama --aspect 9:16 --out projects/demo
```

上游应用保持独立目录和原有许可证；通过 MCP、REST、CLI 或 JSON/文件适配连接。详见 `skills/studio-orchestrator/SKILL.md`。

### AI Editor 本地往返

AI Video Production Editor 桌面版运行后，可将统一项目导出为它的 version 2 项目目录：

```bash
python -m studio.cli export-ai-editor path/to/project.json --out path/to/ai-editor-project
```

然后通过本地 REST 打开并检查（token 自动从 `~/.ai-video-production-editor/studio-connect.json` 读取，不打印）：

```bash
python -m studio.adapters.ai_editor_client health
python -m studio.adapters.ai_editor_client call project_open --args '{"folderPath":"path/to/ai-editor-project"}'
python -m studio.adapters.ai_editor_client call project_get_overview
python -m studio.adapters.ai_editor_client call project_open_phase --args '{"phase":"storyboard"}'
```

## 泰国短视频与歌曲本地化

```bash
# 中泰字幕、配音 cue、平台标题/标签
python -m localization.thai --out localization/examples/door-behind-th

# 本地泰语 TTS / 声音档案（VoiceStudio :3900）
python -m studio.adapters.voice_studio profiles
python -m studio.adapters.voice_studio speak --text "..." --voice PROFILE_ID --language th --out out.wav

# 中文歌转泰语：先准备泰语演唱 guide，再运行 Seed-VC
# 新 checkout 先应用 BigVGAN / WAV 保存兼容补丁（幂等）
python scripts/patch_seedvc.py --root PATH_TO_SEED_VC
# 轻量依赖清单见 studio/seedvc-requirements.txt；运行时复用 CUDA torch
python -m studio.adapters.seed_vc --source guide-th.wav --out svc-out --seed-vc PATH_TO_SEED_VC --run
```

本机已验证：JJLin 300 步 checkpoint + candidate-1，44.1kHz 输出，10 步冒烟推理 RTF 约 0.66–0.74。正式歌曲建议 30 步并逐首试听。

示例包含《门在身后》的泰语字幕、旁白时间轴、平台元数据和《ประตูข้างหลัง》泰语译配歌词。JJlun 权重、参考音频和生成音频保留在本地/私有声库，不进入代码仓库。

### 曼谷完整样片流水线

`examples/bangkok-door/` 提供 30 秒泰语样片的方案、6 镜数据和版本记录。一键重建概念分镜、泰语 TTS、配乐、字幕和 MP4：

```bash
python -m localization.produce_bangkok_sample
```

输出在 `examples/bangkok-door/build/`：MP4、GIF、SRT、配音和 QA JSON。媒体文件保留本地，代码、脚本、字幕与 QA 记录同步到仓库。

### v3 选角、资产与视频节点

`examples/bangkok-door/v3/` 包含阿明选角卡、三模型测试脚本、三视图/人物场景合图提示词、四组生产提示词、6 个节点快照和 A/B/C 音频时间线。配置 FAL key 后运行：

```bash
python examples/bangkok-door/v3/run_model_matrix.py
python examples/bangkok-door/v3/merge_audio_parts.py
```

## 可选：LibTV MCP

有 LibTV 账号时，`libtv_mcp/` 提供 OAuth PKCE 登录、`tools/list`、`tools/call` 和工具 Schema 导出。没有账号时，视频/歌曲技能与 Agent 仍可独立使用。

```bash
python -m libtv_mcp.cli login
python -m libtv_mcp.cli export-tools --out generated
```

生成任务的额度、积分和模型可用性由账号与平台决定。

## 同步到 GitHub

```bash
python scripts/sync_github.py --owner YOUR_GITHUB_USER --repo libtv-creator-skills
```

同步只上传代码、技能和文本示例，自动排除 token、媒体文件、缓存与密钥。

## 持续迭代与版本快照

日常修改技能、提示词、代码、字幕和 QA 后：

```bash
python scripts/sync_github.py --owner changs0899-stack --repo libtv-creator-skills
```

里程碑版本把 MP4、WAV、关键帧和素材署名打成 ZIP，上传到私有仓库的 Pre-release：

```bash
python scripts/publish_snapshot.py --tag studio-snapshot-YYYYMMDD
```

快照包包含 `MANIFEST.json`（文件 SHA-256），并排除 API key、JJLin 参考音频/权重及无关私有文件。版本变更记录写在 `examples/bangkok-door/VERSIONS.md`。

## 本地工作室服务（SQLite + 静态站点）

```bash
python -m server.app
# open http://127.0.0.1:8787/academy
```

或使用 Docker（studio + worker 两个服务，内置 FFmpeg 和泰文/中日韩字体）：

```bash
export STUDIO_TOKEN=$(openssl rand -hex 24)   # 必填：服务对外监听时必须有访问令牌
docker compose up -d --build
# 浏览器打开 http://127.0.0.1:8787 ，首次调用接口时输入 STUDIO_TOKEN
```

`server.app` 监听非本机地址且没有 `STUDIO_TOKEN` 时会拒绝启动。设置令牌后，除 `/api/health` 外的所有 `/api/*` 都需要 `X-Studio-Token`、`Authorization: Bearer` 或 `studio_token` cookie（前端自动处理）。

### 完整制作闭环

剧本/项目 → 分镜 → 图片/视频任务（FAL 或 ComfyUI）→ 版本回写 → 人工审阅 → SRT/EDL/CSV/审阅报告 →
FFmpeg 渲染（**未全部审阅通过只能出草稿**）→ 字幕烧录 + 旁白/BGM 混音（BGM 自动压低）→
成片回写项目 → 泰国发布包 ZIP（成片、SRT、封面、文案、清单）→ 数据 CSV 复盘 → 交付检查 100%。

| 环节 | 接口 / 说明 |
|---|---|
| 上传本地素材 | `POST /api/artifacts/upload?name=x.wav`（图片/视频/音频/SRT，默认上限 1GB） |
| 视频生成 | `video.generate`：`provider=fal`（`FAL_VIDEO_MODEL`）或 `provider=comfyui`（`COMFYUI_URL` + 工作流 JSON，见 `workflows/README.md`） |
| 成本 | 完成时按 `server/pricing.json` 估算写入 `cost`，可用 `STUDIO_PRICING` 指向自己的价目表 |
| 渲染 | `POST /api/render`；有未审阅镜头返回 409，带 `allowUnapproved:true` 出草稿 |
| 成片 | 回写到项目 `finalVideo` / `draftVideo` / `renderVersions` |
| 发布包 | `GET /api/publish-package/<项目ID>`；需正式成片 + 已勾选权利确认 |
| 中断恢复 | worker 启动时把遗留的 `running` 任务标为 `failed`，可直接重试 |

验证（CI 每次提交都会跑，另有 Docker 构建 + compose 冒烟测试）：

```bash
python -m unittest discover -s tests          # 单元测试
python scripts/e2e_pipeline.py                # 服务端全链路：鉴权→上传→ComfyUI 出图/视频→审阅门禁→渲染→混音→回写→发布包→备份恢复
python scripts/e2e_ui_pipeline.py             # 浏览器全链路（Playwright + Chrome，390px）
python scripts/audit_coverage.py              # 运行以上两套 E2E 并生成 coverage-audit.json
```

提供 `/api/health`、学院进度读写、会员/积分目录、本地订单占位、项目/历史状态、资产元数据、任务队列和客户端错误收集。订单状态固定为 `pending_payment`，不执行真实支付；数据库保存在 `server/data/studio.db` 或 Docker volume。

执行队列任务（TTS 需 VoiceStudio；图片/视频需 FAL key 或 ComfyUI；渲染需 FFmpeg）：

```bash
python -m server.worker --once   # 处理一个 queued 任务
python -m server.worker --loop   # 持续轮询
```

项目面板的“导出备份”会优先下载完整工作区 JSON（项目状态、学院进度、资产元数据、任务和订单）；导入时调用 `/api/backup/import` 合并到 SQLite，同时恢复浏览器项目。

导演台可按分镜时间轴导出 **SRT 字幕**（填写台词/旁白/字幕的镜头）、**CMX3600 EDL**（30fps 时间线）、**CSV 分镜表**和 **FFmpeg 渲染计划**，并可按镜头批量创建图像/视频任务。未配置 Provider 时任务保持 `pending_provider`，worker 不会执行或伪造产物。项目详情中的“导出 project.json”生成 `schemaVersion=1.0` 统一项目，包含分镜、时长、景别、运镜、提示词和导出规格；该 JSON 也可通过“导入备份”直接导回项目列表。转入 AI Video Production Editor：

```bash
python -m studio.cli export-ai-editor your.project.json --out path/to/ai-editor-project
```

MP4 时间线渲染还需要 FFmpeg。未加入 PATH 时设置 `FFMPEG_PATH` 指向 `ffmpeg.exe`，worker 会逐镜归一化、拼接，并可按镜头备注烧录 SRT、混入项目 `narrationUrl`（旧字段 `audioUrl`）旁白与 `soundtrackUrl` BGM：

```powershell
$env:FFMPEG_PATH="C:\path\to\ffmpeg.exe"
python -m server.worker --loop
```

任务类型支持：

- `tts.speak`：`text`、`voice`、`language`、`duration`；
- `seedvc.convert`：`source`（干净人声 guide）、`steps`、可选 `target` / `checkpoint` / `config` / `semiTone`；
- `image.generate`：分发时指定 `provider=fal`，worker 调用 FAL 并回写图片 URL。

产物写入 `server/data/artifacts/`，通过 `/api/artifacts/<task-id>.wav` 访问。其他生成类型保留为 failed/unsupported，待接 Provider。

## CI 启用

`ci/ci.yml` 是开箱即用的测试工作流模板。当前 gh token 缺少 `workflow` scope，尚未写入 `.github/workflows/`。授权后执行：

```bash
gh auth refresh -h github.com -s workflow
python scripts/sync_github.py
```

或在 GitHub 网页把 `ci/ci.yml` 复制到 `.github/workflows/ci.yml`。

## License

MIT
