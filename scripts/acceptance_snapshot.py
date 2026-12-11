#!/usr/bin/env python3
"""Machine-readable snapshot of public content and local implementation counts."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "replica" / "libtv-replica"


def assignment_json(name: str):
    text = (WEB / name).read_text(encoding="utf-8")
    positions = [p for p in (text.find("["), text.find("{")) if p >= 0]
    start = min(positions)
    closing = "]" if text[start] == "[" else "}"
    end = text.rfind(closing)
    return json.loads(text[start:end + 1])


def main() -> int:
    feed = assignment_json("community-feed.js")
    activities = assignment_json("activity-content.js")
    articles = assignment_json("academy-articles.js")
    releases = assignment_json("desktop-releases.js")
    skills = sorted(path.name for path in (ROOT / "skills").glob("*/SKILL.md"))
    report = {
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "publicContent": {
            "communityFeedWorks": len(feed),
            "activityRuleDocuments": len(activities),
            "academyArticles": len(articles),
            "skills": len(skills),
            "desktopInstallers": len(releases.get("targets", [])),
        },
        "localWorkflow": [
            "projects/search/duplicate/version-restore",
            "assets/indexeddb/search/batch-attach/task-artifact-save",
            "tasks/filter/notifications/provider-registry",
            "storyboard/review/camera/trim/speed/look/ken-burns/transition",
            "ffmpeg/subtitles/narration-bgm/render-versions",
            "ai-editor-file-roundtrip",
            "publish-kit/metrics/csv/package",
        ],
        "externalPending": [
            "LibTV OAuth/cloud account and official marketplace",
            "payment, invoicing and order fulfillment",
            "paid image/video providers or local model execution",
            "content moderation provider",
            "platform analytics OAuth and auto publishing",
            "live AI Editor MCP state sync (file bridge available)",
        ],
    }
    expected = {"communityFeedWorks": 524, "activityRuleDocuments": 20, "academyArticles": 15, "skills": 16, "desktopInstallers": 3}
    report["ok"] = all(report["publicContent"][key] >= value for key, value in expected.items())
    out = WEB / "acceptance-snapshot.json"
    out.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report["publicContent"], ensure_ascii=False), "ok=", report["ok"])
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
