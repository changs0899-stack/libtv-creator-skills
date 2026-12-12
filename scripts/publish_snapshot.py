#!/usr/bin/env python3
"""Package the local creative media snapshot and attach it to a GitHub Release.

Code/text already lives in the repository; this preserves MP4, WAV and selected
storyboard frames without committing large binaries. Never includes FAL keys,
JJLin reference audio/checkpoints, or unrelated private data.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AI_ROOT = Path(r"D:\AI工具\DeepSeek文档\ai-film-studio")
sys.path.insert(0, str(Path(__file__).parent))
from sync_github import find_gh  # noqa: E402


def collect() -> list[tuple[Path, str]]:
    items: list[tuple[Path, str]] = []

    def add(path: Path, arc: str | None = None):
        if path.exists() and path.is_file():
            items.append((path, arc or path.as_posix()))

    ex = ROOT / "examples" / "bangkok-door"
    for name in ("production-plan.md", "VERSIONS.md", "project.json"):
        add(ex / name, f"bangkok-door/{name}")

    for name in ("bangkok-door-v1.mp4", "preview.gif", "contact-sheet.jpg", "qa-v1.json", "subtitles-th.srt"):
        add(ex / "build" / name, f"bangkok-door/v1/{name}")
    for name in ("bangkok-door-v2.mp4", "preview-v2.gif", "contact-sheet-v2.jpg",
                 "qa-v2.json", "credits-v2.json", "subtitles-th.srt"):
        add(ex / "build-v2" / name, f"bangkok-door/v2/{name}")
    for p in sorted((ex / "build-v2" / "selected").glob("*.jpg")):
        add(p, f"bangkok-door/v2/selected/{p.name}")

    v3 = ex / "v3"
    for p in sorted(v3.rglob("*")):
        if p.is_file() and "__pycache__" not in p.parts and p.suffix.lower() not in {".png", ".jpg", ".jpeg"}:
            add(p, f"bangkok-door/v3/{p.relative_to(v3).as_posix()}")

    audio = AI_ROOT / "projects" / "bangkok-v3-assets" / "audio"
    for p in sorted(audio.glob("part-*.wav")):
        add(p, f"audio/{p.name}")

    voice = AI_ROOT / "projects" / "door-behind-th" / "voice"
    for p in sorted(voice.glob("shot-*.wav")):
        add(p, f"audio/thai-voice/{p.name}")
    svc = AI_ROOT / "projects" / "door-behind-th" / "svc-test"
    for p in sorted(svc.glob("*.wav")):
        add(p, f"audio/seed-vc/{p.name}")
    return items


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", default="changs0899-stack/beymo-creator-skills")
    ap.add_argument("--tag", default="studio-snapshot-20261204")
    ap.add_argument("--title", default="Thai studio workspace snapshot 2026-12-04")
    args = ap.parse_args()

    items = collect()
    if not items:
        raise SystemExit("no snapshot files found")

    # Never package credential-shaped text.
    for path, _ in items:
        if path.suffix.lower() in {".md", ".json", ".txt", ".py", ".srt", ".csv", ".yml", ".yaml"}:
            try:
                if re.search(r"fal_sk_[0-9a-f]{16,}:[0-9a-f]{16,}", path.read_text(encoding="utf-8", errors="ignore")):
                    raise SystemExit(f"credential-shaped key found, aborting: {path}")
            except UnicodeError:
                pass

    out_dir = AI_ROOT / "snapshots" / args.tag
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest = {
        "tag": args.tag,
        "createdAt": datetime.now(timezone.utc).isoformat(),
        "fileCount": len(items),
        "files": [],
    }
    zip_path = out_dir / f"{args.tag}.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as z:
        for path, arc in items:
            data = path.read_bytes()
            manifest["files"].append({
                "path": arc, "bytes": len(data),
                "sha256": hashlib.sha256(data).hexdigest(),
            })
            z.writestr(arc, data)
        z.writestr("MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2))

    notes = out_dir / "RELEASE_NOTES.md"
    notes.write_text(
        "# Thai studio workspace snapshot\n\n"
        "This is a development snapshot, not a final release.\n\n"
        "- v1 and v2 animatic/previews, contact sheets, SRT and QA\n"
        "- v3 casting, prompts, six-node snapshot and timeline\n"
        "- A/B/C audio parts, merged master, Thai TTS and Seed-VC smoke-test audio\n"
        "- asset credits and SHA-256 manifest\n\n"
        "Excluded: API keys, JJLin reference audio/checkpoints, unrelated private files.\n"
        "Current blockers: FAL balance exhausted; face lock, turnaround and AI video generation pending.\n",
        encoding="utf-8",
    )

    gh = find_gh()
    view = subprocess.run([gh, "release", "view", args.tag, "--repo", args.repo],
                          capture_output=True, text=True)
    if view.returncode == 0:
        subprocess.run([gh, "release", "upload", args.tag, str(zip_path), "--repo", args.repo, "--clobber"], check=True)
    else:
        subprocess.run([gh, "release", "create", args.tag, str(zip_path), "--repo", args.repo,
                        "--title", args.title, "--notes-file", str(notes), "--prerelease"], check=True)
    print("SNAPSHOT", zip_path, round(zip_path.stat().st_size / 1024 / 1024, 1), "MB")
    print("RELEASE", f"https://github.com/{args.repo}/releases/tag/{args.tag}")


if __name__ == "__main__":
    main()
