#!/usr/bin/env python3
"""Create/update repository files through the authenticated gh CLI.

No git installation or token handling is required; gh keeps credentials in its
own keyring. Existing remote files are updated with their current SHA.
"""
from __future__ import annotations

import argparse
import base64
import json
import os
import shutil
import subprocess
import tempfile
import urllib.parse
from pathlib import Path

MEDIA = {".png", ".jpg", ".jpeg", ".gif", ".wav", ".mp3", ".mp4", ".mov", ".zip"}
SKIP_PARTS = {".git", "__pycache__", ".venv", "node_modules"}


def find_gh() -> str:
    gh = shutil.which("gh")
    if gh:
        return gh
    for candidate in (r"C:\Program Files\GitHub CLI\gh.exe", r"C:\Program Files (x86)\GitHub CLI\gh.exe"):
        if Path(candidate).exists():
            return candidate
    raise SystemExit("gh CLI not found")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--owner", default=None)
    ap.add_argument("--repo", default="beymo-creator-skills")
    ap.add_argument("--branch", default="main")
    ap.add_argument("--root", default=".")
    args = ap.parse_args()

    gh = find_gh()
    owner = args.owner or subprocess.check_output([gh, "api", "user", "--jq", ".login"], text=True).strip()
    root = Path(args.root).resolve()

    def api(method: str, endpoint: str, body: dict | None = None) -> dict:
        cmd = [gh, "api", "--method", method, endpoint]
        tmp = None
        if body is not None:
            fd, tmp = tempfile.mkstemp(suffix=".json")
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(body, f, ensure_ascii=False)
            cmd += ["--input", tmp]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
            if p.returncode:
                raise RuntimeError(p.stderr[-1200:])
            return json.loads(p.stdout) if p.stdout.strip() else {}
        finally:
            if tmp:
                try: os.unlink(tmp)
                except OSError: pass

    files = []
    for p in sorted(root.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(root)
        if any(part in SKIP_PARTS for part in rel.parts) or p.suffix.lower() in MEDIA:
            continue
        files.append((p, rel))

    print(f"syncing {len(files)} text files to {owner}/{args.repo}:{args.branch}")
    for i, (p, rel) in enumerate(files, 1):
        rel_posix = rel.as_posix()
        endpoint = f"repos/{owner}/{args.repo}/contents/" + urllib.parse.quote(rel_posix, safe="")
        sha = None
        try:
            sha = api("GET", f"{endpoint}?ref={args.branch}").get("sha")
        except RuntimeError:
            pass
        body = {
            "message": ("Update " if sha else "Add ") + rel_posix,
            "content": base64.b64encode(p.read_bytes()).decode("ascii"),
            "branch": args.branch,
        }
        if sha:
            body["sha"] = sha
        try:
            api("PUT", endpoint, body)
        except RuntimeError as e:
            if rel_posix.startswith(".github/workflows/") and "404" in str(e):
                print(f"SKIP {rel_posix}: gh token lacks workflow scope; run `gh auth refresh -s workflow` to upload CI")
                continue
            raise
        print(f"[{i}/{len(files)}] {rel_posix}")
    print(f"done: https://github.com/{owner}/{args.repo}")


if __name__ == "__main__":
    main()
