"""Per-task cost estimation from a local price table (server/pricing.json)."""
from __future__ import annotations

import json
import os
from pathlib import Path

DEFAULT_TABLE = Path(__file__).with_name("pricing.json")


def load_table() -> dict:
    path = Path(os.environ.get("STUDIO_PRICING", str(DEFAULT_TABLE)))
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}


def estimate_cost(kind: str, payload: dict, result: dict, table: dict | None = None) -> float:
    table = load_table() if table is None else table
    prices = table.get(kind) or {}
    provider = str(result.get("provider") or payload.get("provider") or "")
    model = str(result.get("model") or payload.get("model") or "")
    if kind == "image.generate":
        unit = prices.get(model, prices.get(provider, prices.get("default", 0)))
        count = len(result.get("artifacts") or result.get("images") or []) or 1
        return round(float(unit) * count, 4)
    if kind in {"video.generate", "video.chain", "tts.speak", "seedvc.convert"}:
        unit = prices.get(f"{model}_per_second", prices.get(f"{provider}_per_second",
                          prices.get("default_per_second", 0)))
        seconds = float(result.get("seconds") or result.get("durationSec") or payload.get("seconds") or 0)
        return round(float(unit) * seconds, 4)
    return round(float(prices.get("default", 0)), 4)
