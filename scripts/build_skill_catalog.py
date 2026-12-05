#!/usr/bin/env python3
"""Generate the browser-readable skill catalog from skills/*/SKILL.md."""
import json, re
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
skills = []
for path in sorted((ROOT / "skills").glob("*/SKILL.md")):
    text = path.read_text(encoding="utf-8")
    meta = {}
    if text.startswith("---"):
        end = text.find("\n---", 3)
        block = text[3:end] if end >= 0 else ""
        for line in block.splitlines():
            m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line.strip())
            if m:
                meta[m.group(1)] = m.group(2).strip().strip('"').strip("'")
    name = meta.get("name") or path.parent.name
    if any(k in name for k in ("song", "music")):
        category = "audio"
    elif any(k in name for k in ("recon", "creator")):
        category = "system"
    else:
        category = "video"
    sections = re.findall(r"^##\s+(.+)$", text, re.M)[:10]
    skills.append({
        "id": name,
        "directory": path.parent.name,
        "name": name,
        "description": meta.get("description", ""),
        "category": category,
        "sections": sections,
        "path": path.relative_to(ROOT).as_posix(),
    })

out = ROOT / "replica" / "libtv-replica" / "skill-catalog.js"
out.write_text(
    "window.LIBTV_SKILL_CATALOG = " + json.dumps({
        "generatedAt": datetime.now(timezone.utc).isoformat(), "skills": skills,
    }, ensure_ascii=False, indent=1) + ";\n",
    encoding="utf-8",
)
print(f"catalog: {len(skills)} skills -> {out}")
