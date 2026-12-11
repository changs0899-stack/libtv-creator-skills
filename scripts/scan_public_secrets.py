#!/usr/bin/env python3
"""Fail when tracked public files contain likely live credentials.

This is a conservative pattern scan, not a replacement for GitHub secret
scanning. Placeholders and short test tokens intentionally do not match.
"""
from __future__ import annotations

import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "fal-key": re.compile(r"\bFAL_KEY\s*=\s*['\"]?[A-Za-z0-9:_/-]{24,}"),
    "openai-key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}"),
    "github-token": re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{30,}"),
    "aws-access-key": re.compile(r"\bAKIA[0-9A-Z]{16}\b"),
    "private-key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----"),
    "bearer-token": re.compile(r"Authorization\s*[:=]\s*['\"]?Bearer\s+[A-Za-z0-9._~+/-]{30,}"),
    "personal-local-path": re.compile(r"(?:C:\\\\Users\\\\chang|D:\\\\AI工具)"),
}


def tracked_files() -> list[Path]:
    try:
        out = subprocess.run(["git", "ls-files", "-z"], cwd=ROOT, capture_output=True, check=True).stdout
        return [ROOT / name.decode("utf-8") for name in out.split(b"\0") if name]
    except (FileNotFoundError, subprocess.CalledProcessError):
        return [path for path in ROOT.rglob("*") if path.is_file() and ".git" not in path.parts]


def main() -> int:
    findings = []
    for path in tracked_files():
        if not path.is_file() or path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue
        for name, pattern in PATTERNS.items():
            for match in pattern.finditer(text):
                line = text.count("\n", 0, match.start()) + 1
                findings.append(f"{path.relative_to(ROOT)}:{line}: {name}")
    if findings:
        print("Possible credentials found:", file=sys.stderr)
        print("\n".join(findings[:50]), file=sys.stderr)
        return 1
    print("public secret scan: clean")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
