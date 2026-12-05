# LibTV homepage replica

当前阶段复刻 LibTV 未登录用户可见的首页、挑战赛列表与详情、学院及 15 篇公开教程正文、插件、桌面端、3D-BOX 和版本更新公开页。账号授权、真实生成服务和支付暂不接入；登录入口显示待授权提示。

## 项目资料

- [首页功能映射](FUNCTION-MAP.md)：每个公开入口的本地状态及能力边界。
- [复刻进度与证据映射](REPLICA-STATUS.md)：运行时证据、版面核对和覆盖范围。
- [功能缺项清单](FEATURE-GAPS.md)：尚未完成或需要后续服务授权的部分。
- [技能与制作流程盘点](SKILLS-WORKFLOW-AUDIT.md)：区分 LibTV 页面技能入口、本地提示模板、已整理的 Agent Skills、视频/歌曲流程与学院教程目录。
- [学院教程细流程](ACADEMY-TUTORIAL-FLOWS.md)：逐篇摘要 15 篇官方公开文章流程、教程边界和详情 API。
- [高标准视频与歌曲制作规范](STUDIO-PRODUCTION-STANDARD.md)：统一 Skill 使用约定、逐阶段输入/产物/放行条件、视频/歌曲/MV 细流程、质量门和 GitHub 资源准备清单。
- [Framecraft Studio 新工作台](libtv-studio/index.html)：本地多语言制作规划工作台（简体中文/English/ไทย），含原文教程库、Skill 指南、GitHub 资源、项目切换/备份/导入、阶段复核备注和版本事件。
- `../evidence/liblib-tv/`：静态 HTML 与匿名运行时截图、状态采集。
- `../evidence/liblib-tv/public-pages-2026-12-04.md`：新增公开页面的入口、内容与边界记录。
- `../evidence/liblib-tv/anonymous-audit-2026-12-05.md`：20 个活动状态/日期核对、学院入口与本地缺项复查。
- `assets/`：公开首页图片、作品封面及本地演示素材。
- `assets/campaign-*.webp`、`assets/tutorial-*.webp`：挑战赛和学院页公开卡片素材。

## 本地预览

页面由本地静态服务提供：<http://127.0.0.1:8765/>。默认会显示公开首页的双端上线公告，可关闭后浏览页面；右侧新人红包也可关闭。公开页路由：`/activity`、`/activity/{id}`（20 个详情路由）、`/academy`、`/academy/article/{id}`（15 篇教程）、`/plugin`、`/desktop`、`/mobile`、`/3d-box`、`/feature-updates`。

新工作台入口：<http://127.0.0.1:8765/libtv-studio/index.html>。也可在项目文件服务器下打开 `libtv-studio/index.html`。项目保存在当前浏览器 localStorage，可导出/导入 JSON 备份；复核状态是本地计划记录，不能代替真实制作验收。生成/上传/同步服务未连接。界面支持中文、英文、泰文切换；学院教程保留中文原文。

## 证据范围

已在无登录环境查看公开首页与公开子页。20 个活动详情页已录入标题、时间、状态与摘要；其中 11 个已公布获奖作品列表，共 295 条公开作品记录。官网详情还提供公开规则正文，尚未录入本地。学院 15 篇匿名文章正文已接入本地详情页；功能专题筛选/搜索、活动正文、精选作品完整分页/详情与外部下载仍待补，账号内页面暂缓。功能边界见清单。
