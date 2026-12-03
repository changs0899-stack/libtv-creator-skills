from __future__ import annotations

import json
from pathlib import Path

HERE = Path(__file__).parent


def load_components() -> list[dict]:
    data = json.loads((HERE / "components.json").read_text(encoding="utf-8"))
    return data["components"]


def build_plan(goal: str = "libtv-like", commercial: bool = False, local_only: bool = False) -> dict:
    components = {c["id"]: c for c in load_components()}
    if local_only:
        layers = [
            ("production", "ai-video-production-editor"),
            ("editing", "jjyb-autocut"),
        ]
    elif goal == "editing":
        layers = [("editing", "chatcut"), ("remix", "jjyb-autocut")]
    else:
        layers = [
            ("product_shell", "openmontage-drama"),
            ("production_engine", "ai-video-production-editor"),
            ("editing_export", "chatcut"),
            ("agent_orchestration", "openmontage-agent"),
        ]
    if commercial:
        layers = [(role, cid) for role, cid in layers if components[cid].get("commercial", True)]

    selected = []
    for role, cid in layers:
        c = components[cid]
        selected.append({"layer": role, **c})

    return {
        "goal": goal,
        "strategy": "keep upstreams separate; connect through unified project JSON, MCP/REST and file adapters",
        "layers": selected,
        "data_contract": "studio/project.schema.json",
        "first_milestone": "Create one project, 4 shots and one export recipe; verify round-trip before adding providers.",
    }
