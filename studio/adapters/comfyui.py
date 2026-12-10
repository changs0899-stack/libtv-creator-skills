"""ComfyUI HTTP client for image/video workflows.

A workflow is an API-format JSON exported from ComfyUI ("Save (API Format)").
String values containing placeholders are substituted before submission:
  {{prompt}} {{negative}} {{seed}} {{seconds}} {{width}} {{height}} {{image}}
Set COMFYUI_URL (e.g. http://127.0.0.1:8188) and point payload["workflow"] or
COMFYUI_VIDEO_WORKFLOW / COMFYUI_IMAGE_WORKFLOW at the JSON file.
"""
from __future__ import annotations

import json
import os
import random
import time
import urllib.error
import urllib.parse
import urllib.request
import uuid
from pathlib import Path
from typing import Any

MEDIA_KEYS = ("images", "gifs", "videos", "video", "files")


def comfy_url() -> str:
    return os.environ.get("COMFYUI_URL", "").rstrip("/")


def _request(url: str, payload: dict | None = None, timeout: int = 60) -> Any:
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method="POST" if data else "GET",
                                 headers={"Content-Type": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"ComfyUI HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:2000]}") from e
    return json.loads(raw.decode("utf-8") or "{}")


def fill_workflow(workflow: Any, values: dict) -> Any:
    if isinstance(workflow, dict):
        return {k: fill_workflow(v, values) for k, v in workflow.items()}
    if isinstance(workflow, list):
        return [fill_workflow(v, values) for v in workflow]
    if isinstance(workflow, str):
        for key, value in values.items():
            token = "{{" + key + "}}"
            if workflow == token:
                return value  # keep numeric types for whole-field placeholders
            workflow = workflow.replace(token, str(value))
    return workflow


def load_workflow(kind: str, explicit: str = "") -> dict:
    env = "COMFYUI_VIDEO_WORKFLOW" if kind == "video" else "COMFYUI_IMAGE_WORKFLOW"
    path = explicit or os.environ.get(env, "")
    if not path:
        raise ValueError(f"ComfyUI {kind} workflow not configured (payload.workflow or {env})")
    file = Path(path)
    if not file.is_file():
        raise ValueError(f"ComfyUI workflow not found: {path}")
    return json.loads(file.read_text(encoding="utf-8"))


def collect_outputs(history_entry: dict) -> list[dict]:
    files = []
    for node in (history_entry.get("outputs") or {}).values():
        for key in MEDIA_KEYS:
            for item in node.get(key) or []:
                if isinstance(item, dict) and item.get("filename"):
                    files.append(item)
    return files


def run_workflow(workflow: dict, values: dict, base: str = "", timeout_secs: int = 1800,
                 poll: float = 2.0) -> list[dict]:
    base = base or comfy_url()
    if not base:
        raise ValueError("COMFYUI_URL is not set")
    values = {"seed": random.randint(1, 2**31 - 1), **values}
    prompt = fill_workflow(workflow, values)
    client_id = uuid.uuid4().hex
    submitted = _request(f"{base}/prompt", {"prompt": prompt, "client_id": client_id})
    prompt_id = submitted.get("prompt_id")
    if not prompt_id:
        raise RuntimeError(f"ComfyUI rejected workflow: {json.dumps(submitted)[:1500]}")
    deadline = time.time() + timeout_secs
    while time.time() < deadline:
        history = _request(f"{base}/history/{prompt_id}")
        entry = history.get(prompt_id)
        if entry:
            status = entry.get("status") or {}
            if status.get("status_str") == "error":
                raise RuntimeError(f"ComfyUI workflow error: {json.dumps(status)[:1500]}")
            outputs = collect_outputs(entry)
            if outputs or status.get("completed"):
                if not outputs:
                    raise RuntimeError("ComfyUI finished without media outputs")
                return outputs
        time.sleep(poll)
    raise TimeoutError(f"ComfyUI prompt {prompt_id} timed out")


def download_output(item: dict, target: Path, base: str = "") -> int:
    base = base or comfy_url()
    query = urllib.parse.urlencode({"filename": item["filename"], "subfolder": item.get("subfolder", ""),
                                    "type": item.get("type", "output")})
    with urllib.request.urlopen(f"{base}/view?{query}", timeout=600) as r:
        data = r.read()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return len(data)
