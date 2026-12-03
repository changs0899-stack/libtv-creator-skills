from __future__ import annotations

import re
from dataclasses import dataclass

from .skills import Skill, discover_skills

# Stronger keywords first. The router is offline and deterministic; an LLM
# planner can later replace/augment this without changing the Skill format.
RULES: list[tuple[str, list[str]]] = [
    ("studio-orchestrator", ["工作台", "一体化", "openmontage", "chatcut", "jjyb", "影视制作", "合并项目", "剪辑导出"]),
    ("libtv-ai-song", ["歌曲", "歌词", "写歌", "音乐", "配乐", "bgm", "suno", "主题曲", "片尾曲", "ost"]),
    ("character-design-sheet", ["三视图", "锁脸", "角色设定", "人物设定", "角色一致性", "角色参考", "character"]),
    ("storyboard-prompt-builder", ["分镜", "镜头", "storyboard", "图生视频提示词", "视频提示词", "运镜", "景别"]),
    ("libtv-ai-video", ["视频", "短片", "短剧", "漫剧", "广告片", "宣传片", "mv", "成片", "剪辑", "电影感", "剧"]),
    ("skill-creator", ["制作技能", "创建技能", "写技能", "skill", "工作流", "技能模板"]),
    ("libtv-recon", ["拆解", "侦察", "公开接口", "mcp工具", "枚举工具", "功能盘点"]),
]

ORDER = [
    "studio-orchestrator", "skill-creator", "libtv-ai-video", "storyboard-prompt-builder",
    "character-design-sheet", "libtv-ai-song", "libtv-recon",
]


@dataclass
class RouteResult:
    selected: list[Skill]
    scores: dict[str, int]
    rationale: list[str]


def route(text: str, skills: list[Skill] | None = None) -> RouteResult:
    skills = skills or discover_skills()
    by_name = {s.name: s for s in skills}
    low = text.lower()
    scores: dict[str, int] = {}
    rationale: list[str] = []

    for name, words in RULES:
        score = 0
        hits = []
        for word in words:
            count = low.count(word.lower())
            if count:
                score += count * (2 if len(word) >= 3 else 1)
                hits.append(word)
        if score:
            scores[name] = score
            rationale.append(f"{name}: 命中 {', '.join(hits)}")

    selected_names = {name for name, score in scores.items() if score > 0}

    # A full video request needs storyboarding; narrative projects also need
    # character consistency even when the user did not say "three views".
    if "libtv-ai-video" in selected_names:
        selected_names.add("storyboard-prompt-builder")
        if re.search(r"角色|人物|女孩|男孩|主角|故事|短剧|漫剧|剧情", text):
            selected_names.add("character-design-sheet")
    if not selected_names:
        selected_names = {"libtv-ai-video"} if re.search(r"做|生成|创作|出片", text) else {"skill-creator"}
        rationale.append("未命中明确关键词，使用默认创作技能")

    selected = [by_name[n] for n in ORDER if n in selected_names and n in by_name]
    return RouteResult(selected=selected, scores=scores, rationale=rationale)
