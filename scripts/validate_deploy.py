#!/usr/bin/env python3
"""Validate Docker build inputs without requiring a Docker daemon."""
import json, re, shutil, subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
checks = {}

required = [
    "server/app.py", "server/worker.py", "replica/libtv-replica/index.html",
    "replica/libtv-replica/app.js", "replica/libtv-replica/i18n.js",
    "replica/libtv-replica/activity-content.js", "replica/libtv-replica/skill-catalog.js",
    "Dockerfile", "docker-compose.yml", ".dockerignore",
]
missing = [p for p in required if not (ROOT / p).is_file()]
checks["requiredFiles"] = {"ok": not missing, "missing": missing}

dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
copies = re.findall(r"^COPY\s+([^\s]+)\s+([^\s]+)", dockerfile, re.M)
copy_missing = [src for src, _ in copies if not (ROOT / src).exists()]
checks["copySources"] = {"ok": not copy_missing, "copies": copies, "missing": copy_missing}

compose = (ROOT / "docker-compose.yml").read_text(encoding="utf-8")
checks["compose"] = {
    "ok": all(token in compose for token in ("studio:", "8787:8787", "studio-data:/data", "healthcheck:")),
}
ignore = (ROOT / ".dockerignore").read_text(encoding="utf-8")
checks["dockerignore"] = {"ok": all(x in ignore for x in ("server/data", "**/__pycache__", "replica/evidence"))}

docker = shutil.which("docker")
docker_info = None
if docker:
    result = subprocess.run([docker, "info", "--format", "{{.ServerVersion}}"], capture_output=True, text=True, timeout=20)
    docker_info = {"available": result.returncode == 0, "server": result.stdout.strip(), "error": result.stderr[-300:]}
else:
    docker_info = {"available": False, "reason": "docker CLI not found"}
checks["dockerDaemon"] = docker_info

ok = all(v.get("ok", True) for k, v in checks.items() if k != "dockerDaemon")
report = {"ok": ok, "imageBuildExecuted": False, "checks": checks}
print(json.dumps(report, ensure_ascii=False, indent=2))
raise SystemExit(0 if ok else 1)
