"""Minimal FAL queue client for casting tests and image generation.

The key is read from FAL_KEY or the Windows user environment; it is never written
into the repository or printed in results.
"""
from __future__ import annotations

import json
import os
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

QUEUE = "https://queue.fal.run"


def fal_key() -> str:
    key = os.environ.get("FAL_KEY", "").strip()
    if key:
        return key
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, "Environment") as k:
            value, _ = winreg.QueryValueEx(k, "FAL_KEY")
            return str(value).strip()
    except Exception:
        return ""


def _request(url: str, method: str = "GET", payload: dict | None = None, timeout: int = 180) -> Any:
    key = fal_key()
    headers = {"Authorization": f"Key {key}", "Accept": "application/json", "User-Agent": "creator-studio/0.4"}
    data = None
    if payload is not None:
        data = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r:
            raw = r.read().decode("utf-8", "replace")
            return json.loads(raw) if raw.strip() else {}
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")[:3000]
        raise RuntimeError(f"FAL HTTP {e.code}: {detail}") from e


def generate(endpoint: str, prompt: str, extra_input: dict | None = None,
             timeout_secs: int = 600) -> dict:
    payload = {"prompt": prompt, **(extra_input or {})}
    submitted = _request(f"{QUEUE}/{endpoint}", "POST", payload)
    request_id = submitted.get("request_id")
    status_url = submitted.get("status_url") or f"{QUEUE}/{endpoint}/requests/{request_id}/status"
    response_url = submitted.get("response_url") or f"{QUEUE}/{endpoint}/requests/{request_id}"
    deadline = time.time() + timeout_secs
    last = submitted
    while time.time() < deadline:
        status = _request(status_url, "GET")
        last = status
        state = status.get("status")
        if state == "COMPLETED":
            result = _request(response_url, "GET")
            return {"request_id": request_id, "result": result}
        if state in {"ERROR", "FAILED", "CANCELLED"}:
            raise RuntimeError(f"FAL job {state}: {json.dumps(status, ensure_ascii=False)[:2000]}")
        time.sleep(2.5)
    raise TimeoutError(f"FAL job timed out: {json.dumps(last, ensure_ascii=False)[:1000]}")


def collect_image_urls(value: Any) -> list[str]:
    urls: list[str] = []
    if isinstance(value, dict):
        for k, v in value.items():
            if k in {"url", "image_url"} and isinstance(v, str) and v.startswith("http"):
                urls.append(v)
            else:
                urls.extend(collect_image_urls(v))
    elif isinstance(value, list):
        for item in value:
            urls.extend(collect_image_urls(item))
    return list(dict.fromkeys(urls))


def download(url: str, target: Path) -> int:
    req = urllib.request.Request(url, headers={"User-Agent": "creator-studio/0.4"})
    with urllib.request.urlopen(req, timeout=180) as r:
        data = r.read()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    return len(data)
