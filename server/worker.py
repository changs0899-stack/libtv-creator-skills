#!/usr/bin/env python3
"""Local task worker: executes queued TTS jobs through VoiceStudio.

Usage:
    python -m server.worker --once
    python -m server.worker --loop
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import time
import urllib.error
import urllib.request
import wave
from contextlib import closing
from pathlib import Path

from .app import DEFAULT_DB, db_connect, get_state, init_db, list_tasks, now_iso, put_state, update_task

ARTIFACT_DIR = Path(os.environ.get("STUDIO_ARTIFACTS", str(DEFAULT_DB.parent / "artifacts")))
VOICESTUDIO = os.environ.get("VOICESTUDIO_URL", "http://localhost:3900").rstrip("/")


def claim_next(db_path: Path):
    with closing(db_connect(db_path)) as conn:
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT * FROM tasks WHERE status='queued' ORDER BY created_at ASC LIMIT 1"
        ).fetchone()
        if not row:
            conn.commit()
            return None
        task_id = row["id"]
        conn.execute("UPDATE tasks SET status='running', updated_at=? WHERE id=?", (now_iso(), task_id))
        conn.commit()
    task = next(t for t in list_tasks(db_path) if t["id"] == task_id)
    return task


def synthesize_speech(text: str, voice: str, language: str, target: Path,
                      duration: float | None = None, speed: float = 1.0) -> dict:
    payload = {
        "model": "omnivoice", "voice": voice, "input": text,
        "language": language, "response_format": "wav", "speed": speed,
    }
    if duration:
        payload["duration"] = duration
    req = urllib.request.Request(
        VOICESTUDIO + "/v1/audio/speech",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "audio/wav"}, method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = r.read()
    except urllib.error.HTTPError as e:
        raise RuntimeError(f"VoiceStudio HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:1500]}") from e
    if data[:4] != b"RIFF":
        raise RuntimeError(f"VoiceStudio returned non-WAV data: {data[:300]!r}")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    with wave.open(str(target), "rb") as w:
        seconds = w.getnframes() / w.getframerate()
        rate = w.getframerate()
    return {"path": str(target), "seconds": round(seconds, 3), "sampleRate": rate,
            "voice": voice, "language": language}


def run_seedvc(payload: dict, task_id: str) -> dict:
    from studio.adapters.seed_vc import (
        DEFAULT_CKPT, DEFAULT_CONFIG, DEFAULT_ROOT, DEFAULT_TARGET,
        build_command, runtime_env,
    )
    source = Path(str(payload.get("source") or ""))
    if not source.is_file():
        raise ValueError(f"source vocal not found: {source}")
    root = Path(str(payload.get("seedVcRoot") or DEFAULT_ROOT))
    if not (root / "inference.py").is_file():
        raise ValueError(f"Seed-VC checkout not found: {root}")
    output_dir = ARTIFACT_DIR / f"{task_id}-svc"
    output_dir.mkdir(parents=True, exist_ok=True)
    command = build_command(
        source, output_dir,
        checkpoint=Path(payload.get("checkpoint") or DEFAULT_CKPT),
        config=Path(payload.get("config") or DEFAULT_CONFIG),
        target=Path(payload.get("target") or DEFAULT_TARGET),
        steps=int(payload.get("steps") or 30),
        semi_tone=int(payload.get("semiTone") or 0),
    )
    completed = subprocess.run(
        command, cwd=str(root), env=runtime_env(), capture_output=True,
        text=True, encoding="utf-8", errors="replace", timeout=1200,
    )
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "")[-2500:]
        raise RuntimeError(f"Seed-VC failed: {tail}")
    wavs = sorted(output_dir.glob("*.wav"), key=lambda p: p.stat().st_mtime, reverse=True)
    if not wavs:
        raise RuntimeError("Seed-VC finished without a WAV artifact")
    target = ARTIFACT_DIR / f"{task_id}.wav"
    shutil.copy2(wavs[0], target)
    with wave.open(str(target), "rb") as w:
        seconds = w.getnframes() / w.getframerate()
        rate = w.getframerate()
    return {
        "path": str(target), "seconds": round(seconds, 3), "sampleRate": rate,
        "artifactUrl": f"/api/artifacts/{task_id}.wav",
        "source": str(source), "steps": int(payload.get("steps") or 30),
    }


def image_extension(data: bytes) -> str:
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    if data[:6] in {b"GIF87a", b"GIF89a"}:
        return ".gif"
    return ".img"


def archive_images(urls: list[str], task_id: str) -> list[dict]:
    from studio.adapters.fal_image import download
    artifacts = []
    for index, url in enumerate(urls[:4]):
        try:
            provisional = ARTIFACT_DIR / f"{task_id}-{index + 1}"
            size = download(url, provisional)
            suffix = image_extension(provisional.read_bytes()[:16])
            target = provisional.with_suffix(suffix)
            provisional.rename(target)
            artifacts.append({
                "remoteUrl": url, "path": str(target), "bytes": size,
                "artifactUrl": f"/api/artifacts/{target.name}",
            })
        except Exception as exc:
            artifacts.append({"remoteUrl": url, "archiveError": repr(exc)[:500]})
    return artifacts


def run_fal_image(payload: dict, task_id: str = "") -> dict:
    from studio.adapters.fal_image import collect_image_urls, generate
    prompt = str(payload.get("prompt") or "").strip()
    if not prompt:
        raise ValueError("image.generate requires prompt")
    if payload.get("provider") not in {None, "", "fal"}:
        raise ValueError(f"unsupported image provider: {payload.get('provider')}")
    endpoint = str(payload.get("model") or "fal-ai/nano-banana-2.1")
    raw = generate(endpoint, prompt)
    images = collect_image_urls(raw)
    if not images:
        raise RuntimeError("FAL completed without an image URL")
    artifacts = archive_images(images, task_id) if task_id else []
    return {"provider": "fal", "model": endpoint, "images": images, "artifacts": artifacts,
            "request_id": raw.get("request_id"), "remote": True}


def run_task(task: dict, db_path: Path | None = None) -> dict:
    payload = task["payload"]
    if task["kind"] == "render.timeline":
        if db_path is None:
            raise ValueError("render.timeline requires database context")
        from .ffmpeg_render import render_project
        project_id = payload.get("projectId")
        projects = get_state(db_path, "projects") or []
        project = next((p for p in projects if p.get("id") == project_id), None)
        if not project:
            raise ValueError(f"project not found: {project_id}")
        output = ARTIFACT_DIR / f"{task['id']}.mp4"
        return render_project(project, ARTIFACT_DIR, ARTIFACT_DIR / f"{task['id']}-render",
                              output, str(payload.get("ffmpegPath") or ""))
    if task["kind"] == "seedvc.convert":
        return run_seedvc(payload, task["id"])
    if task["kind"] == "image.generate":
        return run_fal_image(payload, task["id"])
    if task["kind"] != "tts.speak":
        raise ValueError(f"unsupported task kind: {task['kind']}")
    text = str(payload.get("text") or "").strip()
    if not text:
        raise ValueError("tts.speak requires text")
    target = ARTIFACT_DIR / f"{task['id']}.wav"
    result = synthesize_speech(
        text=text,
        voice=str(payload.get("voice") or "d20a0d6f"),
        language=str(payload.get("language") or "th"),
        target=target,
        duration=payload.get("duration"),
        speed=float(payload.get("speed") or 1.0),
    )
    result["artifactUrl"] = f"/api/artifacts/{task['id']}.wav"
    return result


def link_image_to_project(db_path: Path, task: dict, result: dict) -> None:
    payload = task.get("payload") or {}
    project_id = payload.get("projectId")
    shot_id = payload.get("shotId")
    if not project_id or not shot_id:
        return
    projects = get_state(db_path, "projects")
    if not isinstance(projects, list):
        return
    artifact = next((a for a in result.get("artifacts", []) if a.get("artifactUrl")), None)
    image_url = artifact["artifactUrl"] if artifact else (result.get("images") or [None])[0]
    if not image_url:
        return
    changed = False
    for project in projects:
        if project.get("id") != project_id:
            continue
        for shot in project.get("storyboard") or []:
            if shot.get("id") != shot_id:
                continue
            asset_ids = shot.setdefault("assetIds", [])
            if task["id"] not in asset_ids:
                asset_ids.append(task["id"])
            versions = shot.setdefault("imageVersions", [])
            versions.append({"url": image_url, "taskId": task["id"], "createdAt": now_iso()})
            shot["imageVersions"] = versions[-12:]
            shot["generatedImage"] = image_url
            shot["imageUrl"] = image_url
            shot["generationStatus"] = "image_ready"
            changed = True
        if changed:
            project["updatedAt"] = now_iso()
    if changed:
        put_state(db_path, "projects", projects)


def link_video_to_project(db_path: Path, task: dict, result: dict) -> None:
    payload = task.get("payload") or {}
    project_id = payload.get("projectId")
    shot_id = payload.get("shotId")
    video_url = result.get("artifactUrl") or (result.get("videos") or [None])[0] or result.get("videoUrl")
    if not project_id or not shot_id or not video_url:
        return
    projects = get_state(db_path, "projects")
    if not isinstance(projects, list):
        return
    changed = False
    for project in projects:
        if project.get("id") != project_id:
            continue
        for shot in project.get("storyboard") or []:
            if shot.get("id") != shot_id:
                continue
            asset_ids = shot.setdefault("assetIds", [])
            if task["id"] not in asset_ids:
                asset_ids.append(task["id"])
            versions = shot.setdefault("videoVersions", [])
            versions.append({"url": video_url, "taskId": task["id"], "createdAt": now_iso()})
            shot["videoVersions"] = versions[-12:]
            shot["generatedVideo"] = video_url
            shot["videoUrl"] = video_url
            shot["generationStatus"] = "video_ready"
            changed = True
        if changed:
            project["updatedAt"] = now_iso()
    if changed:
        put_state(db_path, "projects", projects)


def run_once(db_path: Path = DEFAULT_DB):
    init_db(db_path)
    task = claim_next(db_path)
    if not task:
        return None
    try:
        result = run_task(task, db_path)
        updated = update_task(db_path, task["id"], "completed", result=result, cost=0)
        if task["kind"] == "image.generate":
            link_image_to_project(db_path, task, result)
        elif task["kind"] == "video.generate":
            link_video_to_project(db_path, task, result)
        return updated
    except Exception as e:
        return update_task(db_path, task["id"], "failed", result={"error": repr(e)}, cost=0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=str(DEFAULT_DB))
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--loop", action="store_true")
    ap.add_argument("--interval", type=float, default=3.0)
    args = ap.parse_args()
    db = Path(args.db)
    if args.loop:
        while True:
            task = run_once(db)
            if task:
                print(json.dumps({"id": task["id"], "status": task["status"], "result": task["result"]}, ensure_ascii=False), flush=True)
            time.sleep(args.interval)
    else:
        task = run_once(db)
        if task:
            print(json.dumps({"id": task["id"], "status": task["status"], "result": task["result"]}, ensure_ascii=False, indent=2))
        else:
            print("no queued tasks")


if __name__ == "__main__":
    main()
