"""Render a storyboard into a normalized silent MP4 with FFmpeg."""
from __future__ import annotations

import os
import shutil
import subprocess
from pathlib import Path

from .render import build_render_plan, build_srt


def find_ffmpeg(explicit: str = "") -> str:
    candidate = explicit or os.environ.get("FFMPEG_PATH") or shutil.which("ffmpeg")
    if not candidate:
        raise RuntimeError("FFMPEG_PATH is not set and ffmpeg was not found in PATH")
    if not Path(candidate).is_file():
        raise RuntimeError(f"ffmpeg not found: {candidate}")
    return candidate


LOOK_FILTERS = {
    "cinematic": "eq=contrast=1.08:saturation=0.92",
    "warm": "colorbalance=rs=.08:gs=.02:bs=-.06",
    "cool": "colorbalance=rs=-.05:gs=.02:bs=.08",
    "mono": "hue=s=0",
}


def ken_burns_filter(preset: str, frames: int, width: int = 1080, height: int = 1920, fps: int = 30) -> str:
    frames = max(1, frames)
    center_x = "iw/2-(iw/zoom/2)"
    center_y = "ih/2-(ih/zoom/2)"
    if preset == "zoom_in":
        z = "min(zoom+0.0008,1.15)"
        x, y = center_x, center_y
    elif preset == "zoom_out":
        z = "if(eq(on,0),1.15,max(1.0,zoom-0.0008))"
        x, y = center_x, center_y
    elif preset in {"pan_left", "pan_right"}:
        z = "1.12"
        direction = "on" if preset == "pan_left" else f"({frames}-on)"
        x, y = f"(iw-iw/zoom)*{direction}/{frames}", center_y
    else:
        return ""
    return f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={width}x{height}:fps={fps}"


def segment_command(ffmpeg: str, shot: dict, output: Path, fps: int) -> list[str]:
    source = shot["localPath"]
    video_filter = shot["videoFilter"]
    duration = float(shot["durationSec"])
    use_ken_burns = shot["kind"] == "image" and shot.get("kenBurns") in {"zoom_in", "zoom_out", "pan_left", "pan_right"}
    if use_ken_burns:
        video_filter += "," + ken_burns_filter(shot["kenBurns"], max(1, round(duration * fps)), int(shot.get("width") or 1080), int(shot.get("height") or 1920), fps)
    if LOOK_FILTERS.get(shot.get("look")):
        video_filter += "," + LOOK_FILTERS[shot["look"]]
    if shot["kind"] == "video" and abs(float(shot.get("speed") or 1.0) - 1.0) > 0.001:
        video_filter += f",setpts=PTS/{float(shot['speed']):.3f}"
    if shot.get("transition") == "fade" and duration >= 0.6:
        fade_out_start = max(0.0, duration - 0.2)
        video_filter += f",fade=t=in:st=0:d=0.2,fade=t=out:st={fade_out_start}:d=0.2"
    common = [
        ffmpeg, "-y", "-i", source, "-t", str(shot["durationSec"]),
        "-vf", video_filter, "-r", str(fps), "-an",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-pix_fmt", "yuv420p", str(output),
    ]
    if shot["kind"] == "image" and not use_ken_burns:
        return [ffmpeg, "-y", "-loop", "1", "-i", source, "-t", str(shot["durationSec"])] + common[4:]
    trim_start = float(shot.get("trimStart") or 0)
    if trim_start > 0:
        return [ffmpeg, "-y", "-ss", str(trim_start), "-i", source] + common[4:]
    return common


def run_command(command: list[str], timeout: int = 600, cwd: Path | None = None) -> None:
    completed = subprocess.run(command, capture_output=True, text=True, cwd=cwd,
                               encoding="utf-8", errors="replace", timeout=timeout)
    if completed.returncode != 0:
        tail = (completed.stderr or completed.stdout or "")[-2500:]
        raise RuntimeError(f"ffmpeg failed: {tail}")


def audio_mix_command(ffmpeg: str, video: Path, tracks: list[dict], duration: float, output: Path) -> list[str]:
    """Mix narration + BGM under the silent timeline. Audio is padded/trimmed to the
    video length so the picture is never truncated. BGM ducks under narration."""
    command = [ffmpeg, "-y", "-i", str(video)]
    for track in tracks:
        command += ["-i", track["localPath"]]
    parts = []
    labels = {}
    for i, track in enumerate(tracks, start=1):
        label = f"a{i}"
        fade_filters = []
        if float(track.get("fadeIn") or 0) > 0:
            fade_filters.append(f"afade=t=in:st=0:d={float(track['fadeIn']):.3f}")
        if float(track.get("fadeOut") or 0) > 0:
            fade_start = max(0.0, duration - float(track["fadeOut"]))
            fade_filters.append(f"afade=t=out:st={fade_start:.3f}:d={float(track['fadeOut']):.3f}")
        fades = ("," + ",".join(fade_filters)) if fade_filters else ""
        parts.append(f"[{i}:a]aresample=48000,aformat=channel_layouts=stereo,"
                     f"volume={track['volume']}{fades},apad,atrim=0:{duration}[{label}]")
        labels[track["role"]] = label
    if "narration" in labels and "bgm" in labels:
        parts.append(f"[{labels['narration']}]asplit=2[nar][key]")
        parts.append(f"[{labels['bgm']}][key]sidechaincompress=threshold=0.05:ratio=6:attack=20:release=400[duck]")
        parts.append("[nar][duck]amix=inputs=2:duration=first:normalize=0[aout]")
    else:
        parts.append(f"[{next(iter(labels.values()))}]anull[aout]")
    command += [
        "-filter_complex", ";".join(parts), "-map", "0:v:0", "-map", "[aout]",
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-t", str(duration),
        "-movflags", "+faststart", str(output),
    ]
    return command


def subtitle_filter(project: dict) -> str:
    style = project.get("subtitleStyle") or {}
    size = max(12, min(56, int(style.get("fontSize") or 20)))
    alignment = 8 if style.get("position") == "top" else 2
    outline = max(0, min(6, int(style.get("outline") or 2)))
    margin = 36 if alignment == 2 else 24
    return (f"subtitles=subtitles.srt:force_style='FontSize={size},Alignment={alignment},"
            f"Outline={outline},MarginV={margin}'")


def render_project(project: dict, artifacts_dir: Path, work_dir: Path, output_path: Path,
                   ffmpeg_path: str = "", allow_unapproved: bool = False) -> dict:
    plan = build_render_plan(project, artifacts_dir)
    if plan["missingShots"]:
        raise ValueError(f"missing local media for shots: {plan['missingShots']}")
    if plan["missingAudio"]:
        raise ValueError(f"audio is not available locally: {plan['missingAudio']}")
    if not plan["shots"]:
        raise ValueError("storyboard is empty")
    if plan["unapprovedShots"] and not allow_unapproved:
        raise ValueError(f"shots not approved in review: {plan['unapprovedShots']}")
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
    timeline = work_dir / "timeline.mp4"
    run_command([
        ffmpeg, "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-c", "copy", "-movflags", "+faststart", str(timeline),
    ])
    current = timeline
    srt = build_srt(project)
    subtitle_burned = False
    if srt:
        (work_dir / "subtitles.srt").write_text(srt, encoding="utf-8")
        subtitled = work_dir / "subtitled.mp4"
        run_command([
            ffmpeg, "-y", "-i", current, "-vf", subtitle_filter(project),
            "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
            "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(subtitled),
        ], cwd=work_dir)
        current = subtitled
        subtitle_burned = True
    audio_mixed = False
    tracks = [t for t in plan["audio"] if t["localPath"]]
    if tracks:
        muxed = work_dir / "muxed.mp4"
        run_command(audio_mix_command(ffmpeg, current, tracks, plan["targetDurationSec"], muxed))
        current = muxed
        audio_mixed = True
    shutil.copy2(current, output_path)
    if not output_path.is_file() or output_path.stat().st_size == 0:
        raise RuntimeError("ffmpeg did not create an MP4")
    return {
        "artifactUrl": f"/api/artifacts/{output_path.name}",
        "path": str(output_path), "bytes": output_path.stat().st_size,
        "durationSec": plan["targetDurationSec"], "width": plan["width"],
        "height": plan["height"], "fps": plan["fps"], "shots": len(segments),
        "audio": audio_mixed, "audioTracks": [t["role"] for t in tracks],
        "subtitleBurned": subtitle_burned, "draft": bool(plan["unapprovedShots"]),
    }
