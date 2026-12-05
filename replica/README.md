# libtv-creator-skills（私有）

LibTV 网站复刻资料与 Framecraft Studio 制作工作台。Codex 于 2026-12-04 生成，Claude 于 2026-12-05 修复并整理上传。

> ⚠️ 本仓库应保持 **Private**。`libtv-replica/` 与 `evidence/` 含 LibTV 的品牌、教程原文、活动海报与创作者获奖作品图片，仅供个人学习参考，不得公开发布。

## 目录

| 路径 | 内容 |
| --- | --- |
| `replica/libtv-replica/index.html` 等 | LibTV 未登录公开页面的本地复刻（首页、挑战赛 20 个详情、学院、插件、桌面端、3D-BOX、版本更新） |
| `replica/libtv-replica/libtv-studio/` | Framecraft Studio 工作台：视频 / 歌曲 / MV 流程、阶段审阅记录、项目导入导出、中英泰三语 |
| `replica/libtv-replica/*.md` | 功能映射、功能缺口、复刻进度、制作标准、Skills 流程审计、学院教程流程 |
| `replica/libtv-replica/assets/` | 复刻用图片素材 |
| `replica/evidence/liblib-tv/` | 原站匿名采集证据：静态 HTML、CSS、运行时截图与状态 |

## 本地运行

```powershell
cd replica/libtv-replica
python -m http.server 8765
```

- 复刻站：http://127.0.0.1:8765/
- 工作台：http://127.0.0.1:8765/libtv-studio/index.html

## 未包含

浏览器自动化产生的临时配置目录（`.xxx-profile/`，约 1000 个缓存文件）已排除。

## 尚未接入

账号登录、AI 生成、支付积分、云端同步——见 `libtv-replica/FEATURE-GAPS.md`。
