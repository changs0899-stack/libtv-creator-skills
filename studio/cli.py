from __future__ import annotations

import argparse
import json
import uuid
from datetime import datetime
from pathlib import Path

from .selector import build_plan, load_components


def cmd_components(_: argparse.Namespace) -> int:
    for c in load_components():
        print(f"{c['id']}  [{c['license']}]  {c['repo']}")
        print(f"  role: {c['role']}")
        print(f"  strengths: {', '.join(c['strengths'][:5])}")
    return 0


def cmd_plan(args: argparse.Namespace) -> int:
    plan = build_plan(goal=args.goal, commercial=args.commercial, local_only=args.local_only)
    text = json.dumps(plan, ensure_ascii=False, indent=2)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print("saved", out)
    else:
        print(text)
    return 0


def cmd_init(args: argparse.Namespace) -> int:
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    project = {
        "schemaVersion": "1.0",
        "id": uuid.uuid4().hex,
        "title": args.title,
        "format": args.format,
        "aspectRatio": args.aspect,
        "targetDurationSec": args.duration,
        "language": "zh-CN",
        "style": args.style,
        "logline": args.logline or "",
        "script": {"sourceText": "", "scenes": []},
        "characters": [],
        "locations": [],
        "props": [],
        "shots": [
            {"id": f"shot-{i:02d}", "index": i, "durationSec": 5, "status": "draft",
             "visual": "", "imagePrompt": "", "videoPrompt": "", "referenceIds": [], "assetIds": []}
            for i in range(1, 5)
        ],
        "assets": [],
        "generationJobs": [],
        "timeline": {"tracks": [], "fps": 30},
        "export": {"resolution": "1080x1920" if args.aspect == "9:16" else "1920x1080",
                   "fps": 30, "recipe": "local_ffmpeg"},
        "skillsUsed": ["libtv-ai-video", "storyboard-prompt-builder", "character-design-sheet"],
        "metadata": {"createdAt": datetime.now().isoformat(timespec="seconds")},
    }
    path = out / "project.json"
    path.write_text(json.dumps(project, ensure_ascii=False, indent=2), encoding="utf-8")
    print("project created:", path)
    return 0


def cmd_export_ai_editor(args: argparse.Namespace) -> int:
    from .adapters.ai_editor import export_project
    result = export_project(args.project, args.out)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def main() -> None:
    p = argparse.ArgumentParser(prog="film-studio", description="Unified AI film studio contract and selector")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("components")
    sp.set_defaults(func=cmd_components)

    sp = sub.add_parser("plan")
    sp.add_argument("--goal", default="libtv-like", choices=["libtv-like", "editing", "local"])
    sp.add_argument("--commercial", action="store_true")
    sp.add_argument("--local-only", action="store_true")
    sp.add_argument("--out", default=None)
    sp.set_defaults(func=cmd_plan)

    sp = sub.add_parser("init-project")
    sp.add_argument("title")
    sp.add_argument("--format", default="short_drama", choices=["short_drama", "feature", "commercial", "music_video", "documentary", "social"])
    sp.add_argument("--aspect", default="9:16")
    sp.add_argument("--duration", type=float, default=30)
    sp.add_argument("--style", default="cinematic")
    sp.add_argument("--logline", default="")
    sp.add_argument("--out", default=".")
    sp.set_defaults(func=cmd_init)

    sp = sub.add_parser("export-ai-editor", help="export unified project JSON to AI Video Production Editor format")
    sp.add_argument("project")
    sp.add_argument("--out", required=True)
    sp.set_defaults(func=cmd_export_ai_editor)

    args = p.parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
