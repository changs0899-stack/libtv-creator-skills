#!/usr/bin/env python3
"""Audit the production loop.

Two layers:
  * codeMarkers  - cheap presence check that each feature's entry point still exists;
  * functional   - actually runs scripts/e2e_pipeline.py (server+worker+FFmpeg) and
                   scripts/e2e_ui_pipeline.py (real page in Chrome) and records the results.
allLocalChecksPass is true only when the functional suites pass. Use --markers-only for a
quick offline check (reported as not verified).
"""
from __future__ import annotations

import json
import os
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "replica" / "libtv-replica"
APP = (WEB / "app.js").read_text(encoding="utf-8")
SERVER_TEXT = "\n".join(path.read_text(encoding="utf-8") for path in (ROOT / "server").glob("*.py"))

CHECKS = {
    "academy_search_filter": "setupAcademyTools",
    "academy_progress": "readAcademyProgress",
    "academy_practice_materials": "academy-practice",
    "activity_rules": "LIBTV_ACTIVITY_CONTENT",
    "showcase_author_sort": "openAuthorWorks",
    "commerce_orders": "openCommerceView",
    "skill_import_versions": "saveCustomSkills",
    "local_tasks": "openTaskCenter",
    "provider_registry": "/api/providers",
    "task_retry_cancel_cost": "data-task-action",
    "image_archive_versions": "imageVersions",
    "video_result_linking": "videoVersions",
    "storyboard_srt_edl_csv": "projectToEDL",
    "unified_project_roundtrip": "unifiedToLocalProject",
    "ffmpeg_render": "render.timeline",
    "subtitle_audio_render": "subtitleBurned",
    "review_workflow": "assessDelivery",
    "thai_publish_kit": "buildPublishKit",
    "publish_metrics_csv": "parsePublishMetricsCSV",
    "full_backup": "libtv-full-workspace",
    "trilingual_ui": "LIBTV_BASE",
    "responsive_audit": "responsive-report.json",
    "ai_editor_health": "/api/integrations/ai-editor",
    "video_executor": "run_comfyui",
    "render_review_gate": "unapprovedShots",
    "render_write_back": "link_render_to_project",
    "publish_package_zip": "/api/publish-package/",
    "artifact_upload": "/api/artifacts/upload",
    "api_token_auth": "STUDIO_TOKEN",
}

SUITES = {
    "pipeline": ["scripts/e2e_pipeline.py"],
    "ui": ["scripts/e2e_ui_pipeline.py"],
}


def run_suite(name: str, script: list[str]) -> dict:
    with tempfile.TemporaryDirectory() as tmp:
        report = Path(tmp) / f"{name}.json"
        try:
            done = subprocess.run([sys.executable, *script, "--report", str(report)], cwd=ROOT,
                                  capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=900)
        except subprocess.TimeoutExpired:
            return {"ok": False, "error": "timeout"}
        if report.is_file():
            data = json.loads(report.read_text(encoding="utf-8"))
            return {"ok": data["ok"], "passed": data["passed"], "total": data["total"],
                    "failed": [s["step"] for s in data["steps"] if not s["ok"]]}
        return {"ok": False, "error": (done.stderr or done.stdout)[-800:]}

EXTERNAL = [
    "real image/video provider balance (FAL) or a local ComfyUI model + workflow",
    "LibTV OAuth, live registration, cloud projects and official skill marketplace",
    "real payment, invoicing and order fulfillment",
    "content moderation provider",
    "Docker image build is verified in GitHub Actions (docker-build job), not on the dev machine",
    "Thai native review of long-form articles and campaign rules",
]


def main() -> int:
    results = {}
    for name, marker in CHECKS.items():
        if marker == "LIBTV_ACTIVITY_CONTENT":
            ok = (WEB / "activity-content.js").is_file()
        elif marker == "responsive-report.json":
            ok = (WEB / "mobile-audit" / "responsive-report.json").is_file()
        else:
            ok = marker in APP or marker in SERVER_TEXT
        results[name] = ok
    skills = len(list((ROOT / "skills").glob("*/SKILL.md")))
    markers_only = "--markers-only" in sys.argv
    functional = {}
    if not markers_only:
        if not (os.environ.get("FFMPEG_PATH") or shutil.which("ffmpeg")):
            functional["pipeline"] = {"ok": False, "error": "ffmpeg not installed"}
        else:
            functional["pipeline"] = run_suite("pipeline", SUITES["pipeline"])
            functional["ui"] = run_suite("ui", SUITES["ui"])
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "publicRepository": "changs0899-stack/libtv-creator-skills",
        "pages": "https://changs0899-stack.github.io/libtv-creator-skills/",
        "skills": skills,
        "codeMarkers": results,
        "implemented": sum(results.values()),
        "total": len(results),
        "functional": functional,
        "functionallyVerified": bool(functional) and all(v.get("ok") for v in functional.values()),
        "allLocalChecksPass": all(results.values()) and skills >= 16
                              and bool(functional) and all(v.get("ok") for v in functional.values()),
        "externalDependencies": EXTERNAL,
        "testCommand": "python -m unittest discover -s tests",
        "e2eCommands": ["python scripts/e2e_pipeline.py", "python scripts/e2e_ui_pipeline.py"],
    }
    out = WEB / "coverage-audit.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("implemented", "total", "functionallyVerified", "allLocalChecksPass", "skills")}, ensure_ascii=False))
    for name, value in functional.items():
        print(name, json.dumps(value, ensure_ascii=False))
    missing = [k for k, ok in results.items() if not ok]
    if missing:
        print("MISSING", missing)
    return 0 if report["allLocalChecksPass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
