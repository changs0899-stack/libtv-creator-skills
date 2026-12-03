# 公开 Skill 线索与自有等价实现

## 首页作品卡片中明确出现的内置技能

| skillKey | 名称 | templateUuid | 公开来源 |
|---|---|---|---|
| `storyboard-prompt-builder-6fc0978574fc42009792ba8b00fa0464` | SD2.5 专业视频分镜提示词生成器 | `8395d9fc36414ccbaca161e7f0404b93` | 首页“山河为诺”作品的 `skillTemplateList` |
| `character-design-sheet-generator-6fc0978574fc42009792ba8b00fa0464` | 角色三视图设定｜锁定脸部 | `c9ccb813007f4470b6bcbf13b8e4a877` | 同一作品卡片 |

这两个标识来自公开首页 RSC 数据，只证明作品引用了对应技能模板，不包含技能正文、私有提示词或参数。

## 首页出现的其他技能/作品名称

- Skill：东方巨构天宫仙境
- 以及“商业广告、教学教程、专业影视、动漫游戏、教育生活、TV 工具箱”等分类下的作者作品。

这些名称可能是作者自建 Skill、作品标题或包装标签；公开卡片没有给出可下载的技能正文。

## 公开路由探测（2026-12-03）

- `/skills`：404。
- `/skill-market`：404。
- `/mcp`：404（MCP 实际端点是 `https://mcp.liblib.tv/mcp`）。
- `/skill`：HTTP 200，但返回的是首页应用外壳，技能面板需要在浏览器内交互或登录后打开。
- `/academy`：HTTP 200，公开课程页可见《LibTV x 黄白丨LibTV 的第一门 AI 课》；完整课程与跟练配置在登录/购课后加载。

## 已写好的等价能力

没有取得上面两个模板的内部正文，但本仓库已经提供可独立使用的同名等价技能：

- `skills/character-design-sheet/SKILL.md`：角色三视图、锁脸与一致性检查。
- `skills/storyboard-prompt-builder/SKILL.md`：剧本/分镜表合成图片与视频提示词。
- 完整视频 SOP 与更多模板：`skills/ai-video/SKILL.md` 及其 `references/`。

这些实现依据公开名称、界面字段与实际创作流程重新编写，后续可用账号内实测结果继续校准。

## 获取账号内 Skills 的正确顺序

1. 完成 `libtv-mcp login`。
2. 运行 `libtv-mcp export-tools`，检查是否有 skill/template/project 相关工具。
3. 在浏览器登录后打开 Skills → 全部 Skill / 我的 Skill，记录公开列表与详情。
4. 对作者公开允许复制的技能，使用“另存为/使用/查看详情”等平台内功能；私有、付费或仅审核中的内容以账号权限和作者设置为准。
5. 将确认可复用的公开模板整理为 `skills/` 下的 Markdown，并在本文件记录来源、版本和验证状态。
