# 核心服务开通清单

模型与外部服务按阶段接入；未开通前，界面、数据结构、本地流程和测试继续补齐，不伪造生成结果。

## P0：创作生成

| 服务 | 环境变量/配置 | 用途 | 当前状态 |
|---|---|---|---|
| FAL | `FAL_KEY` | Nano Banana、Seedream、GPT Image、Wan 等图像/视频 | key 已验证，余额耗尽，待充值 |
| BytePlus / 火山方舟 | `ARK_API_KEY` | Seedream / Seedance 官方通道 | 待开通 |
| Google Gemini / Imagen | `GEMINI_API_KEY` | Imagen、Gemini 评审与连续性检查 | 待开通 |
| OpenAI | `OPENAI_API_KEY` | GPT Image、剧本/翻译等 | 待开通 |
| Replicate | `REPLICATE_API_TOKEN` | 备用开源图像/视频模型 | 待开通 |
| 本地 ComfyUI | `COMFYUI_URL` | 不按次计费的本地图像/视频 | 待部署模型 |
| VoiceStudio | `VOICESTUDIO_URL` | 本地 TTS、声音档案、泰语旁白 | 已运行 `:3900` |
| Seed-VC / JJLin | 本地 checkpoint + reference | 歌声转换 | 已跑通冒烟推理 |

## P1：账号、内容与发布

| 服务 | 用途 | 开通项 |
|---|---|---|
| LibTV 账号 OAuth | 官方技能目录、云项目、我的课程、活动报名、社区 | 测试账号与授权 |
| YouTube Data API | 泰语发布、播放/留存数据 | Google Cloud OAuth + API key |
| TikTok for Developers | 视频发布与数据 | 应用审核与 OAuth |
| Instagram / Meta Graph API | Reels 发布与 insights | Meta 应用、主页/账号授权 |
| 内容审核 | 文本/图片/视频合规 | 供应商 key 或本地审核模型 |
| 对象存储 / CDN | 媒体、封面、素材包 | 本地 MinIO 可先；云上 S3/R2/OSS 后续 |
| 邮件 / 短信 | 登录验证、通知、订单 | SMTP 或短信服务商 |

## P2：商业化与平台化

| 模块 | 所需配置 |
|---|---|
| 会员/积分/订单 | 商品与价格表、订单数据库、配额规则 |
| 支付 | Stripe / 微信支付 / 支付宝商户号与回调密钥 |
| 发票/企业采购 | 开票服务商、企业 CRM/联系表单 |
| 团队协作 | 组织/角色/邀请、实时同步或 CRDT 服务 |
| 错误监控 | Sentry DSN 或自建日志收集 |
| 3D-BOX | MiniMax M4 / 3D 生成服务与配额 |
| 插件市场 | LibTV marketplace 权限、插件签名与审核 |
| 桌面安装包 | Windows/macOS 代码签名证书与发布流程 |

## 可先本地完成

- 学院搜索、分类、学习进度、素材包、跟练入口。
- 活动官方规则外链、状态快照和报名门槛提示。
- 会员/积分/订单/企业采购的界面与本地数据模型。
- 中/英/泰文案切换、字幕规范、发布检查表。
- SQLite 项目/资产/任务/进度存储、Docker 与 E2E 测试。
- 统一任务队列、成本记录、失败重试与本地 FFmpeg 导出。

> 密钥只保存在本机环境变量或平台 Secrets，不写入仓库。开通后按 Provider 文档核对模型 ID、价格、限流与可用地区。
