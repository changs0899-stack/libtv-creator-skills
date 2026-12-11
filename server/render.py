"""Build a deterministic local FFmpeg render plan from storyboard shots."""
from __future__ import annotations

from pathlib import Path
from urllib.parse import urlparse
from urllib.request import url2pathname


RESOLUTIONS = {
    "9:16": (1080, 1920),
    "16:9": (1920, 1080),
    "1:1": (1080, 1080),
    "4:5": (1080, 1350),
}


def artifact_path(url: str, artifacts_dir: Path) -> Path | None:
    if not url:
        return None
    parsed = urlparse(url)
    if parsed.path.startswith("/api/artifacts/"):
        name = Path(parsed.path).name
        candidate = artifacts_dir / name
        return candidate if candidate.is_file() else None
    if parsed.scheme == "file":
        candidate = Path(url2pathname(parsed.path))
        return candidate if candidate.is_file() else None
    if not parsed.scheme and url:
        candidate = Path(url)
        return candidate if candidate.is_file() else None
    return None


def srt_timestamp(seconds: float) -> str:
    total_ms = max(0, round(seconds * 1000))
    h, rem = divmod(total_ms, 3_600_000)
    m, rem = divmod(rem, 60_000)
    s, ms = divmod(rem, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def build_srt(project: dict) -> str:
    cursor = 0.0
    index = 1
    blocks = []
    for shot in project.get("storyboard") or []:
        start = cursor
        duration = min(30, max(0.5, float(shot.get("seconds") or 3)))
        cursor += duration
        text = str(shot.get("note") or "").strip()
        if not text:
            continue
        blocks.append(f"{index}\n{srt_timestamp(start)} --> {srt_timestamp(cursor)}\n{text}\n")
        index += 1
    return "\n".join(blocks)


AUDIO_FIELDS = ("narrationUrl", "audioUrl", "soundtrackUrl")


def audio_tracks(project: dict) -> list[dict]:
    """Narration (narrationUrl, legacy audioUrl) and background music (soundtrackUrl)."""
    tracks = []
    narration = project.get("narrationUrl") or project.get("audioUrl") or ""
    if narration:
        tracks.append({"role": "narration", "url": narration,
                       "volume": float(project.get("narrationVolume") or project.get("audioVolume") or 1.0),
                       "fadeIn": float(project.get("narrationFadeIn") or 0),
                       "fadeOut": float(project.get("narrationFadeOut") or 0)})
    if project.get("soundtrackUrl"):
        tracks.append({"role": "bgm", "url": project["soundtrackUrl"],
                       "volume": float(project.get("bgmVolume") or project.get("musicVolume") or 0.35),
                       "fadeIn": float(project.get("musicFadeIn") or 0),
                       "fadeOut": float(project.get("musicFadeOut") or 0)})
    return tracks


def build_render_plan(project: dict, artifacts_dir: Path, fps: int = 30) -> dict:
    aspect = project.get("aspectRatio") or "9:16"
    width, height = RESOLUTIONS.get(aspect, (1080, 1920))
    shots = []
    missing = []
    for index, shot in enumerate(project.get("storyboard") or [], start=1):
        video_url = shot.get("generatedVideo") or shot.get("videoUrl") or ""
        image_url = shot.get("generatedImage") or shot.get("imageUrl") or ""
        source_url = video_url or image_url
        kind = "video" if video_url else "image" if image_url else "missing"
        path = artifact_path(source_url, artifacts_dir)
        duration = min(30, max(0.5, float(shot.get("seconds") or 3)))
        item = {
            "index": index,
            "shotId": shot.get("id"),
            "kind": kind,
            "width": width, "height": height,
            "sourceUrl": source_url,
            "localPath": str(path) if path else None,
            "durationSec": duration,
            "trimStart": max(0.0, float(shot.get("trimStart") or 0)),
            "transition": shot.get("transition") or "cut",
            "speed": max(0.25, min(4.0, float(shot.get("speed") or 1.0))),
            "look": shot.get("look") or "none",
            "kenBurns": shot.get("kenBurns") or "none",
            "approved": shot.get("reviewStatus") == "approved",
            "reviewStatus": shot.get("reviewStatus") or "draft",
            "output": f"segments/shot-{index:03d}.mp4",
            "videoFilter": (
                f"scale={width}:{height}:force_original_aspect_ratio=decrease,"
                f"pad={width}:{height}:(ow-iw)/2:(oh-ih)/2:black,"
                f"fps={fps},format=yuv420p"
            ),
        }
        if kind == "missing" or (source_url and not path):
            missing.append(index)
        shots.append(item)
    unapproved = [s["index"] for s in shots if not s["approved"]]
    audio = []
    missing_audio = []
    for track in audio_tracks(project):
        path = artifact_path(track["url"], artifacts_dir)
        audio.append({**track, "localPath": str(path) if path else None})
        if not path:
            missing_audio.append(track["role"])
    return {
        "schema": "libtv-render-plan/v1",
        "projectId": project.get("id"),
        "title": project.get("title"),
        "width": width, "height": height, "fps": fps,
        "targetDurationSec": round(sum(s["durationSec"] for s in shots), 3),
        "shots": shots,
        "missingShots": missing,
        "ready": bool(shots) and not missing and not missing_audio,
        "unapprovedShots": unapproved,
        "reviewReady": bool(shots) and not unapproved,
        "audio": audio,
        "missingAudio": missing_audio,
        "subtitleFile": f"subtitles/{project.get('id', 'project')}.srt",
        "concatFile": "concat.txt",
        "note": "Normalize each segment to the same codec/fps/size, concat, then mix subtitles/audio. Remote URLs must be downloaded before local rendering.",
    }
