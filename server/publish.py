"""Build the Thailand platform publish package: final MP4, SRT, cover, captions, manifest."""
from __future__ import annotations

import hashlib
import io
import json
import shutil
import subprocess
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from .render import artifact_path, build_srt

PLATFORMS = [
    {"id": "youtube", "name": "YouTube Shorts", "spec": "1080x1920 9:16, <=60s, #Shorts"},
    {"id": "tiktok", "name": "TikTok", "spec": "1080x1920 9:16, keep text out of bottom/right UI"},
    {"id": "reels", "name": "Instagram Reels", "spec": "1080x1920 9:16, cover 1080x1920"},
]


def publish_blockers(project: dict, artifacts_dir: Path) -> list[str]:
    blockers = []
    final = project.get("finalVideo") or ""
    if not final:
        blockers.append("final video not rendered")
    elif not artifact_path(final, artifacts_dir):
        blockers.append("final video file missing")
    kit = project.get("publishKit") or {}
    if not kit:
        blockers.append("publish kit not saved")
    elif not (kit.get("checks") or {}).get("rights"):
        blockers.append("rights confirmation not checked")
    return blockers


def extract_cover(video: Path, at: float = 1.0) -> bytes | None:
    ffmpeg = shutil.which("ffmpeg")
    if not ffmpeg:
        return None
    done = subprocess.run([ffmpeg, "-v", "error", "-ss", str(at), "-i", str(video), "-frames:v", "1",
                           "-f", "image2", "-c:v", "mjpeg", "-q:v", "3", "pipe:1"], capture_output=True, timeout=60)
    return done.stdout if done.returncode == 0 and done.stdout else None


def build_publish_package(project: dict, artifacts_dir: Path) -> bytes:
    blockers = publish_blockers(project, artifacts_dir)
    if blockers:
        raise ValueError("; ".join(blockers))
    video = artifact_path(project["finalVideo"], artifacts_dir)
    kit = project.get("publishKit") or {}
    caption = "\n\n".join(x for x in [kit.get("title", ""), kit.get("caption", ""), kit.get("hashtags", "")] if x)
    files: dict[str, bytes] = {
        "video.mp4": video.read_bytes(),
        "subtitles.srt": build_srt(project).encode("utf-8"),
        "caption.txt": caption.encode("utf-8"),
    }
    cover = extract_cover(video)
    if cover:
        files["cover.jpg"] = cover
    manifest = {
        "schema": "libtv-publish-package/v1",
        "projectId": project.get("id"), "title": project.get("title"),
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "platforms": PLATFORMS, "checks": kit.get("checks") or {},
        "files": {name: {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()} for name, data in files.items()},
        "note": "Upload manually; this package does not call platform accounts.",
    }
    files["manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=2).encode("utf-8")
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in files.items():
            zf.writestr(name, data, compress_type=zipfile.ZIP_STORED if name.endswith(".mp4") else zipfile.ZIP_DEFLATED)
    return buffer.getvalue()
