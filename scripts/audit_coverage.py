#!/usr/bin/env python3
"""Audit local replica/workspace coverage and record external-only dependencies."""
from __future__ import annotations

import json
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
}

EXTERNAL = [
    "real image/video provider balance and video executor",
    "LibTV OAuth, live registration, cloud projects and official skill marketplace",
    "real payment, invoicing and order fulfillment",
    "content moderation provider",
    "Docker daemon image build",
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
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "publicRepository": "changs0899-stack/libtv-creator-skills",
        "pages": "https://changs0899-stack.github.io/libtv-creator-skills/",
        "skills": skills,
        "localChecks": results,
        "implemented": sum(results.values()),
        "total": len(results),
        "allLocalChecksPass": all(results.values()) and skills >= 16,
        "externalDependencies": EXTERNAL,
        "testCommand": "python -m unittest discover -s tests",
        "e2eCommand": "python scripts/e2e_chrome.py",
    }
    out = WEB / "coverage-audit.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("implemented", "total", "allLocalChecksPass", "skills")}, ensure_ascii=False))
    missing = [k for k, ok in results.items() if not ok]
    if missing:
        print("MISSING", missing)
    return 0 if report["allLocalChecksPass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
