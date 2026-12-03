---
name: skill-creator
description: 创建、改写、自测并同步 Agent/LibTV 技能。把一次成功的创作流程整理成 SKILL.md、输入输出契约、模板与检查清单，支持 DSH YAML frontmatter 和 LibTV 五段式。用户提到制作 Skill、写技能、整理工作流、上传技能或同步技能仓库时使用。
---

# Skill Creator

## 做什么

把可复用的工作流写成 Agent 能执行的 `SKILL.md`，并配齐模板、示例、测试用例和版本记录。

## 怎么做

1. 用一句话定义任务边界：这个技能只解决哪一类问题。
2. 写清必填输入、可选输入和缺省值，避免反复追问。
3. 把专家判断写成有序步骤：先做什么、何时确认、什么情况下停止。
4. 定义输出格式：表格、JSON、Markdown、文件或任务清单。
5. 把长模板、提示词和示例放入 `references/`，保持主文件精炼。
6. 用三个用例自测：最小输入、信息不全、异常约束。
7. 更新技能索引并同步 GitHub。

## DSH / 通用 Agent 格式

```text
skills/<skill-name>/
├─ SKILL.md
└─ references/
   └─ template.md
```

```markdown
---
name: skill-name
description: 说明能力和触发关键词；用户提到哪些词时加载。
---

# 标题

## 做什么
## 需要什么输入
## 怎么做
## 产出什么
## 什么时候问你
```

`name` 使用小写字母、数字和连字符；`description` 要包含任务词和用户常用说法。

## LibTV 导入格式

LibTV 单文件可直接使用五段正文；文件夹模式必须在根目录放全大写 `SKILL.md`，可带多个 `.md` 资料。发布时另填名称、一句话介绍、使用场景、如何使用、输出内容、类型、封面与案例。

## 质量检查

- [ ] 没有未替换的占位符。
- [ ] 输入、默认值、输出和停止条件明确。
- [ ] 至少有一个可复制模板或示例。
- [ ] 不含 token、Cookie、隐私和未授权素材。
- [ ] 三个测试用例均能得到预期结构。
- [ ] 技能索引与 README 已更新。

## 同步

```bash
python scripts/sync_github.py --owner YOUR_GITHUB_USER --repo libtv-creator-skills
```
