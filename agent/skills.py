from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS_DIR = ROOT / "skills"


@dataclass
class Skill:
    name: str
    description: str
    path: Path
    body: str

    @property
    def directory(self) -> Path:
        return self.path.parent


def _frontmatter(text: str) -> dict[str, str]:
    if not text.startswith("---"):
        return {}
    end = text.find("\n---", 3)
    if end < 0:
        return {}
    block = text[3:end]
    data = {}
    for line in block.splitlines():
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line.strip())
        if m:
            data[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    return data


def discover_skills(skills_dir: Path | None = None) -> list[Skill]:
    base = skills_dir or SKILLS_DIR
    skills: list[Skill] = []
    if not base.exists():
        return skills
    for path in sorted(base.glob("*/SKILL.md")):
        text = path.read_text(encoding="utf-8")
        meta = _frontmatter(text)
        skills.append(Skill(
            name=meta.get("name") or path.parent.name,
            description=meta.get("description", ""),
            path=path,
            body=text,
        ))
    return skills


def get_skill(name: str) -> Skill | None:
    return next((s for s in discover_skills() if s.name == name), None)
