#!/usr/bin/env python3
"""Mirror ignored local media/state/artifacts into the PRIVATE runtime repository.

Usage:
    python scripts/sync_runtime.py            # copy + manifest only
    python scripts/sync_runtime.py --push     # commit and push to private origin

Set LIBTV_RUNTIME_REPO if the private checkout is not ../libtv-studio-runtime.
Never push this data to the public code repository.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNTIME = Path(os.environ.get("LIBTV_RUNTIME_REPO", str(ROOT.parent / "libtv-studio-runtime")))
EXCLUDE = re.compile(r"__pycache__|\.pyc$")


def git(*args: str, cwd: Path = ROOT) -> str:
    return subprocess.check_output(["git", *args], cwd=cwd, text=True, encoding="utf-8", errors="replace")


def main() -> int:
    rels = [r for r in git("ls-files", "--others", "-i", "--exclude-standard").splitlines() if not EXCLUDE.search(r)]
    manifest = []
    for rel in rels:
        source = ROOT / rel
        if not source.is_file():
            continue
        target = RUNTIME / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(source.read_bytes())
        manifest.append({"path": rel, "bytes": target.stat().st_size,
                          "sha256": hashlib.sha256(target.read_bytes()).hexdigest()})
    RUNTIME.mkdir(parents=True, exist_ok=True)
    (RUNTIME / "MANIFEST.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"runtime files: {len(manifest)}, bytes: {sum(x['bytes'] for x in manifest)}, target: {RUNTIME}")
    if "--push" in sys.argv:
        git("add", "-A", cwd=RUNTIME)
        git("commit", "-m", "Sync local studio runtime artifacts", cwd=RUNTIME)
        git("push", "origin", "main", cwd=RUNTIME)
        print("pushed to private runtime origin")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
