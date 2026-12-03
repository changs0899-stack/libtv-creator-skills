from __future__ import annotations

import csv
import re
from datetime import datetime
from pathlib import Path

from .router import RouteResult


def safe_name(name: str) -> str:
    value = re.sub(r'[\\/:*?"<>|]+', "-", name).strip()
    return value or datetime.now().strftime("project-%Y%m%d-%H%M%S")


def _write_plan(path: Path, idea: str, route_result: RouteResult) -> None:
    lines = [
        "# 执行计划",
        "",
        f"创意/需求：{idea or '待补充'}",
        "",
        "## 技能调用顺序",
        "",
    ]
    for i, skill in enumerate(route_result.selected, 1):
        rel = skill.path.relative_to(Path(__file__).resolve().parents[1])
        lines.append(f"{i}. **{skill.name}** — {skill.description}")
        lines.append(f"   指令文件：`{rel.as_posix()}`")
    lines += ["", "## 路由依据", ""]
    lines.extend(f"- {x}" for x in route_result.rationale)
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def create_project(kind: str, name: str, idea: str, out_root: Path, route_result: RouteResult) -> Path:
    out_root.mkdir(parents=True, exist_ok=True)
    base = safe_name(name)
    path = out_root / base
    suffix = 1
    while path.exists():
        path = out_root / f"{base}-{suffix}"
        suffix += 1
    path.mkdir(parents=True)

    (path / "项目简报.md").write_text(
        f"# {base}\n\n- 类型：{kind}\n- 创建时间：{datetime.now().isoformat(timespec='seconds')}\n"
        f"- 创意/需求：{idea or '待补充'}\n\n"
        "## 默认规格\n\n"
        "- 短片：15–30 秒、9:16、单镜约 5 秒、先试 1–2 镜再批量。\n"
        "- 歌曲：华语流行、90 BPM、完整版本 + 15 秒短片片段。\n"
        "- 未提供的细节由 Agent 给出默认值并在方案中注明。\n",
        encoding="utf-8",
    )
    _write_plan(path / "执行计划.md", idea, route_result)

    if kind == "video":
        with (path / "分镜表.csv").open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["镜号", "时长", "景别", "运镜", "画面内容", "光线/情绪", "台词/旁白", "音效/音乐", "参考资产", "分镜图提示词", "视频运动提示词"])
            for i in range(1, 5):
                writer.writerow([f"{i:02d}", 5, "待定", "待定", "根据创意填写", "待定", "", "", "", "确认分镜后合成", "确认首帧与动作后合成"])
        (path / "生成清单.md").write_text(
            "# 生成清单\n\n"
            "1. 确认剧本与角色/场景/道具。\n"
            "2. 生成角色三视图与关键场景。\n"
            "3. 填完 4 镜分镜表并合成提示词。\n"
            "4. 先试生成镜 01 与镜 04。\n"
            "5. 确认一致性后批量生成分镜图与视频。\n"
            "6. 生成旁白/歌曲/音效，剪辑并导出。\n"
            "7. 记录模型、参数、任务 ID、积分消耗与失败原因。\n",
            encoding="utf-8",
        )
    else:
        (path / "歌词模板.md").write_text(
            "# 歌词模板\n\n"
            "## 风格提示词\n\n"
            "Cinematic pop, 90 BPM, A minor, clear Mandarin vocal, piano, synth pads, restrained bass, subtle drums.\n\n"
            "## [Intro]\n\n（前奏/环境声）\n\n"
            "## [Verse 1]\n\n主歌 1：交代人物、场景与目标。\n\n"
            "## [Pre-Chorus]\n\n情绪推进，引出副歌。\n\n"
            "## [Chorus]\n\n副歌：第一句放核心记忆点。\n\n"
            "## [Verse 2]\n\n主歌 2：推进冲突或转折。\n\n"
            "## [Outro]\n\n收尾并淡出。\n",
            encoding="utf-8",
        )
    return path
