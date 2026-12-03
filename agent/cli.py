from __future__ import annotations

import argparse
from pathlib import Path

from .projects import create_project
from .router import route
from .skills import discover_skills, ROOT


def cmd_skills(_: argparse.Namespace) -> int:
    for skill in discover_skills():
        print(f"{skill.name}\n  {skill.description}\n  {skill.path.relative_to(ROOT)}")
    return 0


def cmd_route(args: argparse.Namespace) -> int:
    result = route(args.text)
    print("调用顺序：")
    for i, skill in enumerate(result.selected, 1):
        print(f"{i}. {skill.name}")
    print("\n依据：")
    for item in result.rationale:
        print("-", item)
    return 0


def cmd_new(args: argparse.Namespace) -> int:
    idea = args.idea or args.theme or ""
    kind_words = {"video": "视频 短片", "song": "歌曲 音乐"}[args.kind]
    result = route(f"{kind_words} {idea}")
    out = Path(args.out) if args.out else ROOT / "projects"
    path = create_project(args.kind, args.name, idea, out, result)
    print(f"项目已创建：{path}")
    for p in sorted(path.iterdir()):
        print("-", p.name)
    return 0


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="creator-agent", description="Offline Skill router and project scaffolder")
    sub = p.add_subparsers(dest="command", required=True)

    sp = sub.add_parser("skills", help="list installed skills")
    sp.set_defaults(func=cmd_skills)

    sp = sub.add_parser("route", help="route a natural-language request to skills")
    sp.add_argument("text")
    sp.set_defaults(func=cmd_route)

    sp = sub.add_parser("new", help="create a video or song project scaffold")
    sp.add_argument("kind", choices=["video", "song"])
    sp.add_argument("name")
    sp.add_argument("--idea", default="")
    sp.add_argument("--theme", default="", help="alias of --idea for song projects")
    sp.add_argument("--out", default=None)
    sp.set_defaults(func=cmd_new)
    return p


def main() -> None:
    args = build_parser().parse_args()
    raise SystemExit(args.func(args))


if __name__ == "__main__":
    main()
