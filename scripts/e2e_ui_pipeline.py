#!/usr/bin/env python3
"""Browser E2E of the production loop through the real replica page (Playwright + Chrome).

Covers what only the frontend does: token prompt, SRT/EDL/CSV export, delivery check,
render write-back via the task watcher, publish ZIP download, metrics CSV import, 390px layout.

    python scripts/e2e_ui_pipeline.py [--report out.json] [--chrome /usr/bin/google-chrome]
"""
from __future__ import annotations

import argparse
import json
import os
import shutil
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOKEN = "ui-" + os.urandom(8).hex()


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def upload(base: str, path: Path) -> str:
    req = urllib.request.Request(f"{base}/api/artifacts/upload?name={path.name}", data=path.read_bytes(),
                                 method="POST", headers={"X-Studio-Token": TOKEN})
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read())["artifactUrl"]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default="")
    ap.add_argument("--chrome", default=os.environ.get("CHROME_PATH") or shutil.which("google-chrome")
                    or shutil.which("chromium") or "")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright

    tmp = Path(tempfile.mkdtemp(prefix="libtv-ui-e2e-"))
    run = lambda *a: subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *a], check=True)
    run("-f", "lavfi", "-i", "color=c=0x3366aa:s=720x1280", "-frames:v", "1", str(tmp / "s1.png"))
    run("-f", "lavfi", "-i", "color=c=0xaa6633:s=720x1280", "-frames:v", "1", str(tmp / "s2.png"))
    run("-f", "lavfi", "-i", "sine=f=330:d=4", str(tmp / "voice.wav"))

    port = free_port()
    env = {**os.environ, "STUDIO_DB": str(tmp / "data" / "studio.db"), "STUDIO_ARTIFACTS": str(tmp / "data" / "artifacts"),
           "STUDIO_TOKEN": TOKEN, "PORT": str(port), "HOST": "127.0.0.1", "PYTHONPATH": str(ROOT)}
    server = subprocess.Popen([sys.executable, "-m", "server.app"], cwd=ROOT, env=env)
    worker = subprocess.Popen([sys.executable, "-m", "server.worker", "--loop", "--interval", "0.3"], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    steps = []

    def check(name, ok, detail=None):
        steps.append({"step": name, "ok": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail and not ok else ""), flush=True)

    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(base + "/api/health", timeout=1)
                break
            except OSError:
                time.sleep(0.2)
        urls = {name: upload(base, tmp / name) for name in ("s1.png", "s2.png", "voice.wav")}
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=args.chrome or None, args=["--no-sandbox"])
            page = browser.new_page(viewport={"width": 390, "height": 844}, accept_downloads=True)
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            prompts = []
            page.on("dialog", lambda d: (prompts.append(d.message), d.accept(TOKEN if d.type == "prompt" else None)))
            page.goto(base + "/", wait_until="domcontentloaded")
            page.wait_for_function("() => typeof saveProjects === 'function'", timeout=30_000)
            page.wait_for_timeout(1500)
            check("token prompt shown and accepted for protected API", any("STUDIO_TOKEN" in m for m in prompts), prompts)

            page.evaluate("""(urls) => {
              const now = new Date().toISOString();
              projects = [{ id: 'ui1', title: 'UI E2E', prompt: 'test', mode: 'canvas', model: 'x', status: 'draft',
                aspectRatio: '9:16', narrationUrl: urls['voice.wav'], audioUrl: urls['voice.wav'],
                createdAt: now, updatedAt: now,
                storyboard: [
                  { id: 'a', scene: 'เปิด', visual: 'door', shotSize: '中景', seconds: 2, note: 'สวัสดีครับ', generatedImage: urls['s1.png'], reviewStatus: 'approved' },
                  { id: 'b', scene: '结尾', visual: 'key', shotSize: '特写', seconds: 2, note: '钥匙发光', generatedImage: urls['s2.png'], reviewStatus: 'approved' },
                ] }];
              saveProjects();
            }""", urls)
            page.wait_for_timeout(500)
            exports = page.evaluate("""() => { const p = projects[0];
              return { srt: projectToSRT(p), edl: projectToEDL(p), csv: projectToCSV(p) }; }""")
            check("SRT export has both cues with timing", "00:00:02,000 --> 00:00:04,000" in exports["srt"]
                  and "สวัสดีครับ" in exports["srt"], exports["srt"][:200])
            check("EDL export is CMX3600 with 2 events", "TITLE:" in exports["edl"] and "002 " in exports["edl"], exports["edl"][:200])
            check("CSV export has header + 2 rows", len([l for l in exports["csv"].strip().splitlines() if l.strip()]) >= 3)

            before = page.evaluate("() => assessDelivery(projects[0]).blockers")
            check("delivery check flags missing final render", "正式成片已渲染" in before, before)

            page.evaluate("""async () => {
              const r = await fetch('/api/render', { method: 'POST', headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ projectId: 'ui1' }) });
              if (!r.ok) throw new Error('render ' + r.status);
              watchServerTasks();
            }""")
            page.wait_for_function("() => Boolean(projects[0]?.finalVideo)", timeout=180_000)
            check("render result written back into the page via task watcher", True)

            page.evaluate("() => openDelivery('ui1')")
            video_ok = page.evaluate("""() => new Promise((resolve) => {
              const v = document.querySelector('.delivery-report video');
              if (!v) return resolve(false);
              if (v.readyState >= 1) return resolve(v.duration > 3);
              v.addEventListener('loadedmetadata', () => resolve(v.duration > 3), { once: true });
              v.addEventListener('error', () => resolve(false), { once: true });
              setTimeout(() => resolve(false), 15000);
            })""")
            check("delivery dialog plays the final MP4 (artifact auth via cookie)", video_ok)
            overflow = page.evaluate("() => document.documentElement.scrollWidth - window.innerWidth")
            check("390px: delivery dialog has no horizontal overflow", overflow <= 1, overflow)
            page.evaluate("() => closeDialog()")

            page.evaluate("() => openPublishKit('ui1')")
            page.wait_for_timeout(300)
            check("reopening a dialog right after closing keeps its content (close-event race)",
                  page.evaluate("() => document.querySelectorAll('[data-publish-check]').length") == 4)
            page.locator('[data-publish-check="rights"]').check(timeout=10_000)
            with page.expect_download(timeout=60_000) as dl:
                page.locator("[data-download-package]").click()
            zpath = tmp / "pkg.zip"
            dl.value.save_as(zpath)
            import zipfile
            names = zipfile.ZipFile(zpath).namelist()
            check("publish ZIP downloaded from the UI", {"video.mp4", "subtitles.srt", "manifest.json"} <= set(names), names)

            metrics = page.evaluate("""() => {
              const rows = parsePublishMetricsCSV('platform,views,likes,comments,shares,recordedAt\\ntiktok,1000,80,10,10,2026-12-01\\nyoutube,500,20,5,0,2026-12-01');
              projects[0].publishMetrics = rows; saveProjects();
              return summarizePublishMetrics(rows); }""")
            check("metrics CSV import and review totals", metrics["views"] == 1500 and abs(metrics["engagementRate"] - 0.0833) < 0.001, metrics)

            final = page.evaluate("() => assessDelivery(projects[0])")
            check("delivery check reaches 100%", final["score"] == 100, final["blockers"])
            check("no uncaught page errors", not errors, errors[:3])
            browser.close()
    finally:
        for proc in (worker, server):
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(s["ok"] for s in steps)
    report = {"schema": "libtv-ui-e2e/v1", "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "passed": passed, "total": len(steps), "ok": bool(steps) and passed == len(steps), "steps": steps}
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{passed}/{len(steps)} steps passed")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
