"""Export unified project JSON into an AI Video Production Editor folder.

The upstream format is version 2 with storyBible + projectHub.shotPrompts.
Media paths are left empty until generated assets are attached; this exporter
only carries script, references as text, shots and prompts.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path


def from_editor_project(data: dict) -> dict:
    """Convert AI Editor v2 project.json back to the unified contract."""
    bible = data.get("storyBible") or {}
    shots = []
    editor_metadata = ((data.get("metadata") or {}).get("libtv") or {})
    for record in (data.get("projectHub") or {}).get("shotPrompts") or []:
        index = int(record.get("shot") or len(shots) + 1)
        dialogue = record.get("voiceoverText") or ""
        settings = record.get("libtvSettings") or {}
        shots.append({
            "id": f"ai-editor-{index}", "index": index,
            "durationSec": float(settings.get("durationSec") or record.get("durationSec") or 3),
            "shotSize": record.get("cameraAngle") or "",
            "cameraMove": record.get("cameraMovement") or record.get("motionPrompt") or "",
            "visual": record.get("description") or "",
            "imagePrompt": record.get("prompt") or "",
            "videoPrompt": record.get("motionPrompt") or "",
            "dialogue": [{"text": dialogue}] if dialogue else [],
            "sfx": dialogue, "status": settings.get("reviewStatus") or "draft",
            "reviewStatus": settings.get("reviewStatus") or "draft",
            "reviewNote": settings.get("reviewNote") or "",
            "trimStart": settings.get("trimStart") or 0,
            "transition": settings.get("transition") or "cut",
            "speed": settings.get("speed") or 1,
            "look": settings.get("look") or "none",
            "kenBurns": settings.get("kenBurns") or "none",
            "cameraPreset": settings.get("cameraPreset"),
            "generatedImage": settings.get("generatedImage") or "",
            "generatedVideo": settings.get("generatedVideo") or "",
            "referenceIds": record.get("characters") or [],
            "assetIds": [],
        })
    shots.sort(key=lambda shot: shot["index"])
    return {
        "schemaVersion": "1.0", "id": str(data.get("projectUuid") or data.get("name") or "ai-editor-import"),
        "title": data.get("name") or bible.get("title") or "AI Editor Project",
        "format": "short_drama", "aspectRatio": data.get("aspectRatio") or "9:16",
        "targetDurationSec": sum(shot["durationSec"] for shot in shots) or 30,
        "language": "zh-CN", "style": "cinematic",
        "logline": bible.get("logline") or "",
        "script": {"sourceText": bible.get("script") or "", "scenes": []},
        "characters": [{"id": c.get("name"), "name": c.get("name")} for c in bible.get("characters") or []
                        if (isinstance(c, dict) and c.get("name")) or isinstance(c, str)],
        "locations": [], "props": [], "shots": shots,
        "assets": [], "generationJobs": [], "timeline": {"tracks": [], "fps": 30},
        "export": {"recipe": "ai_editor", "fps": 30},
        "metadata": {"source": "ai-editor-v2", "savedAt": data.get("savedAt"), **editor_metadata},
    }


def export_project(unified_path: str | Path, out_dir: str | Path) -> dict:
    src = Path(unified_path)
    project = json.loads(src.read_text(encoding="utf-8"))
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)

    characters = project.get("characters") or []
    locations = project.get("locations") or []
    props = project.get("props") or []
    char_by_id = {c.get("id"): c for c in characters}
    loc_by_id = {loc.get("id"): loc for loc in locations}

    shots = sorted(project.get("shots") or [], key=lambda s: s.get("index", 0))
    shot_records = []
    script_lines = []

    for shot in shots:
        refs = shot.get("referenceIds") or []
        char_names = [char_by_id[r].get("name", r) for r in refs if r in char_by_id]
        environment = next((loc_by_id[r].get("name") for r in refs if r in loc_by_id), None)
        dialogue = shot.get("dialogue") or []
        if isinstance(dialogue, list):
            voices = []
            for d in dialogue:
                if isinstance(d, dict):
                    text = d.get("text") or d.get("line") or ""
                    who = d.get("character") or d.get("speaker") or ""
                    voices.append(f"{who}：{text}" if who else text)
                else:
                    voices.append(str(d))
            voiceover = "\n".join(v for v in voices if v)
        else:
            voiceover = str(dialogue)

        visual = shot.get("visual") or shot.get("imagePrompt") or ""
        prompt = shot.get("imagePrompt") or visual
        motion = shot.get("videoPrompt") or ""
        settings = {key: shot[key] for key in (
            "durationSec", "trimStart", "transition", "speed", "look", "kenBurns",
            "cameraPreset", "reviewStatus", "reviewNote", "generatedImage", "generatedVideo",
        ) if key in shot}
        shot_records.append({
            "shot": int(shot.get("index") or len(shot_records) + 1),
            "prompt": prompt,
            "description": visual,
            "characters": char_names,
            "environment": environment,
            "motionPrompt": motion,
            "voiceoverText": voiceover,
            "durationSec": shot.get("durationSec") or 3,
            "cameraAngle": shot.get("shotSize") or "",
            "cameraMovement": shot.get("cameraMove") or "",
            "libtvSettings": settings,
        })
        script_lines.append(
            f"镜头 {shot.get('index')}｜{shot.get('durationSec', 5)}s｜"
            f"{shot.get('shotSize', '')}｜{shot.get('cameraMove', '')}\n"
            f"{visual}\n" + (f"台词/旁白：{voiceover}\n" if voiceover else "")
        )

    script = (project.get("script") or {}).get("sourceText") or "\n\n".join(script_lines)
    plot_beats = "\n".join(f"{s.get('index')}. {s.get('visual', '')}" for s in shots)
    guidelines = (
        f"画幅：{project.get('aspectRatio', '9:16')}；风格：{project.get('style', 'cinematic')}。"
        "保持角色脸型、发型、服装、道具与场景方向一致；每个镜头只执行一个主要动作。"
    )

    source_metadata = project.get("metadata") or {}
    libtv_metadata = {}
    for key in ("subtitleStyle", "narrationVolume", "musicVolume", "audioUrl",
                "narrationFadeIn", "narrationFadeOut", "musicFadeIn", "musicFadeOut"):
        value = project.get(key, source_metadata.get(key))
        if value is not None:
            libtv_metadata[key] = value

    project_file = {
        "version": 2,
        "name": project.get("title", "Untitled"),
        "savedAt": datetime.now(timezone.utc).isoformat(),
        "storyBible": {
            "title": project.get("title", "Untitled"),
            "logline": project.get("logline", ""),
            "characters": [
                {"name": c.get("name", ""), "description": c.get("description", "")}
                for c in characters
            ],
            "plotBeats": plot_beats,
            "script": script,
            "productionGuidelines": guidelines,
        },
        "references": [],
        "avatars": [],
        "mediaItems": [],
        "timelineClips": [],
        "timelineTracks": [],
        "waveformCache": {},
        "projectHub": {"shotPrompts": shot_records},
        "metadata": {
            "exportedFrom": "unified-project-v1",
            "locations": locations,
            "props": props,
            "libtv": libtv_metadata,
        },
    }
    (out / "project.json").write_text(json.dumps(project_file, ensure_ascii=False, indent=2), encoding="utf-8")
    scripts_dir = out / "scripts"
    scripts_dir.mkdir(exist_ok=True)
    (scripts_dir / "script.txt").write_text(script, encoding="utf-8")
    return {"out": str(out), "shots": len(shot_records), "projectJson": str(out / "project.json")}
