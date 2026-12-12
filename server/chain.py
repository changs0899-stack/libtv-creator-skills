#!/usr/bin/env python3
"""Long-shot video by chaining short segments (分段接龙长镜头).

Each segment is an image-to-video call; the last frame of segment N becomes the
first frame of segment N+1, then all segments are joined with FFmpeg. This lets a
cheap 5-second model produce a continuous 15-30 second shot, and a bad segment can
be regenerated on its own (片段重拍).

Run directly (no database needed):
    python -m server.chain plan.json --out long.mp4

plan.json:
    {
      "image": "https://.../first-frame.png",      # first frame (URL, data URI or local path)
      "tailImage": "https://.../last-frame.png",   # optional: last frame of the final segment
      "model": "fal-ai/kling-video/v2.1/standard/image-to-video",
      "tailImageKey": "tail_image_url",            # input name the model uses for a last frame
      "segments": [
        {"prompt": "镜头固定微距特写 ...", "seconds": 5},
        {"prompt": "镜头缓慢拉远 ...", "seconds": 5}
      ]
    }

Or queue it through the task API with kind "video.chain" and provider "fal".
"""
from __future__ import annotations

import argparse
import base64
import json
import mimetypes
import shutil
import subprocess
from pathlib import Path

DEFAULT_MODEL = "fal-ai/kling-video/v2.1/standard/image-to-video"
MAX_SEGMENTS = 8


def _ffmpeg(explicit: str = "") -> str:
    path = explicit or shutil.which("ffmpeg") or ""
    if not path:
        raise RuntimeError("ffmpeg not found; install it or set ffmpegPath")
    return path


def to_data_uri(path: Path) -> str:
    mime = mimetypes.guess_type(path.name)[0] or "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def resolve_image(value: str, artifacts_dir: Path) -> str:
    """URLs and data URIs pass through; local artifact paths become data URIs FAL can read."""
    if not value or value.startswith(("http://", "https://", "data:")):
        return value
    if value.startswith("/api/artifacts/"):
        local = artifacts_dir / value.split("/api/artifacts/", 1)[1]
    else:
        local = Path(value)
    if not local.is_file():
        raise FileNotFoundError(f"image not found: {value}")
    return to_data_uri(local)


def extract_last_frame(video: Path, output: Path, ffmpeg: str = "") -> Path:
    output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [_ffmpeg(ffmpeg), "-y", "-v", "error", "-sseof", "-0.5", "-i", str(video),
           "-update", "1", "-q:v", "2", str(output)]
    subprocess.run(cmd, check=True, timeout=120)
    if not output.is_file() or output.stat().st_size == 0:
        raise RuntimeError(f"could not extract last frame from {video.name}")
    return output


def concat_videos(parts: list[Path], output: Path, ffmpeg: str = "") -> Path:
    """Join segments, dropping the first frame of segments 2..N (it repeats the previous last frame)."""
    output.parent.mkdir(parents=True, exist_ok=True)
    cmd = [_ffmpeg(ffmpeg), "-y", "-v", "error"]
    for p in parts:
        cmd += ["-i", str(p)]
    chains, labels = [], []
    for i in range(len(parts)):
        trim = "trim=start_frame=1," if i > 0 else ""
        chains.append(f"[{i}:v]{trim}setpts=PTS-STARTPTS,scale=trunc(iw/2)*2:trunc(ih/2)*2,setsar=1,fps=30[v{i}]")
        labels.append(f"[v{i}]")
    graph = ";".join(chains) + ";" + "".join(labels) + f"concat=n={len(parts)}:v=1:a=0[out]"
    cmd += ["-filter_complex", graph, "-map", "[out]", "-c:v", "libx264", "-preset", "veryfast",
            "-crf", "20", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output)]
    subprocess.run(cmd, check=True, timeout=900)
    return output


def run_chain(payload: dict, task_id: str, artifacts_dir: Path, generate_segment) -> dict:
    """generate_segment(segment_payload, segment_task_id) -> dict with 'path', like run_fal_video."""
    segments = list(payload.get("segments") or [])
    if not segments:
        raise ValueError("video.chain requires segments")
    if len(segments) > MAX_SEGMENTS:
        raise ValueError(f"video.chain allows at most {MAX_SEGMENTS} segments")
    if not payload.get("image"):
        raise ValueError("video.chain requires image (the first frame)")
    model = str(payload.get("model") or DEFAULT_MODEL)
    ffmpeg = str(payload.get("ffmpegPath") or "")
    work = artifacts_dir / f"{task_id}-chain"
    work.mkdir(parents=True, exist_ok=True)

    image = resolve_image(str(payload["image"]), artifacts_dir)
    tail = resolve_image(str(payload.get("tailImage") or ""), artifacts_dir)
    tail_key = str(payload.get("tailImageKey") or "tail_image_url")
    parts, done = [], []
    for i, seg in enumerate(segments):
        prompt = str(seg.get("prompt") or "").strip()
        if not prompt:
            raise ValueError(f"segment {i + 1} has no prompt")
        extra = dict(payload.get("input") or {})
        extra.update(seg.get("input") or {})
        if tail and i == len(segments) - 1:
            extra[tail_key] = tail
        seg_payload = {"prompt": prompt, "image": image, "model": seg.get("model") or model,
                       "seconds": seg.get("seconds") or payload.get("seconds") or 5, "input": extra}
        result = generate_segment(seg_payload, f"{task_id}-s{i + 1}")
        path = Path(result["path"])
        parts.append(path)
        done.append({"index": i + 1, "artifactUrl": result.get("artifactUrl"),
                     "seconds": float(seg_payload["seconds"]), "model": seg_payload["model"]})
        if i < len(segments) - 1:
            frame = extract_last_frame(path, work / f"s{i + 1}-last.jpg", ffmpeg)
            image = to_data_uri(frame)

    name = f"{task_id}.mp4"
    output = artifacts_dir / name
    concat_videos(parts, output, ffmpeg)
    total = sum(s["seconds"] for s in done)
    return {"provider": "fal", "model": model, "segments": done, "artifactUrl": f"/api/artifacts/{name}",
            "path": str(output), "seconds": total, "remote": True}


def main():
    ap = argparse.ArgumentParser(description="Generate a long shot by chaining image-to-video segments")
    ap.add_argument("plan", help="JSON plan file (see module docstring)")
    ap.add_argument("--out", default="chain.mp4")
    ap.add_argument("--work", default="chain-work")
    args = ap.parse_args()
    from .worker import run_fal_video
    import server.worker as worker
    payload = json.loads(Path(args.plan).read_text(encoding="utf-8"))
    work = Path(args.work)
    worker.ARTIFACT_DIR = work
    result = run_chain(payload, "chain", work, run_fal_video)
    shutil.copyfile(result["path"], args.out)
    print(json.dumps({"out": args.out, "seconds": result["seconds"], "segments": len(result["segments"])},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
