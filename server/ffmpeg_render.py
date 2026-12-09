"""Render a storyboard into a normalized silent MP4 with FFmpeg."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .render import build_render_plan


def find_ffmpeg(explicit: str = "") -> str:
    candidate = explicit or os.environ.get("FFMPEG_PATH") or shutil.which("ffmpeg")
    if not candidate:
        raise RuntimeError("FFMPEG_PATH is not set and ffmpeg was not found in PATH")
    if not Path(candidate).is_file():
        raise RuntimeError(f"ffmpeg not found: {candidate}")
    return candidate


def segment_command(ffmpeg: str, shot: dict, output: Path, fps: int) -> list[str]:
    source = shot["localPath"]
    common = [
        ffmpeg, "-y", "-i", source, "-t", str(shot["durationSec"]),
        "-vf", shot["videoFilter"], "-r", str(fps), "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", str(output),
    ]
    if shot["kind"] == "image":
        return [ffmpeg, "-y", "-loop", "1", "-i", source, "-t", str(shot["durationSec"])] + common[4:]
    return common


def run_command(command: list[str], timeout: int = 600) -> None:
    completed = subprocess.run(command, capture_output=True, text=True,
                               encoding="utf-8", errors="replace", timeout=timeout)
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "")[-2500:]
        raise RuntimeError(f"ffmpeg failed: {tail}")


def render_project(project: dict, artifacts_dir: Path, work_dir: Path, output_path: Path,
                   ffmpeg_path: str = "") -> dict:
    plan = build_render_plan(project, artifacts_dir)
    if not plan["ready"]:
        raise ValueError(f"missing local media for shots: {plan['missingShots']}")
    ffmpeg = find_ffmpeg(ffmpeg_path)
    work_dir.mkdir(parents=True, exist_ok=True)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    segments = []
    for shot in plan["shots"]:
        output = work_dir / f"shot-{shot['index']:03d}.mp4"
        run_command(segment_command(ffmpeg, shot, output, plan["fps"]))
        segments.append(output)
    concat = work_dir / "concat.txt"
    concat.write_text("\n".join(f"file '{p.as_posix().replace(chr(39), chr(39) + chr(92) + chr(39) + chr(39))}'" for p in segments), encoding="utf-8")
    run_command([
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(output_path),
    ])
    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise RuntimeError("ffmpeg did not create an MP4")
    return {
        "artifactUrl": f"/api/artifacts/{output_path.name}",
        "path": str(output_path), "bytes": output_path.stat().st_size,
        "durationSec": plan["targetDurationSec"], "width": plan["width"],
        "height": plan["height"], "fps": plan["fps"], "shots": len(segments),
        "audio": False, "subtitleBurned": False,
    }
