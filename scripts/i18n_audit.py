#!/usr/bin/env python3
"""Find Chinese UI text still visible after switching the replica to Thai (or English).

Starts server.app on a temp DB, opens every route and the main dialogs in Chrome via
Playwright, and lists text nodes that still contain CJK characters. Long-form content
(academy articles, campaign rule bodies) is reported separately and does not fail the run.

    python scripts/i18n_audit.py --lang th [--json out.json] [--strict]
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
ROUTES = ["/", "/academy", "/activity", "/desktop", "/mobile", "/feature-updates", "/plugin", "/3d-box"]
DIALOGS = [
    "renderProjectList()", "openProject(projects[0].id)", "openDirectorBoard(projects[0].id)",
    "openDelivery(projects[0].id)", "openPublishKit(projects[0].id)", "openSkills()", "openLogin()",
    "openAssetLibrary()", "openMoreMenu()", "openCommerceView('membership')", "openCommerceView('credits')",
    "openCommerceView('enterprise')", "openTaskCenter()", "openInfoView('3d')", "openInfoView('plugins')",
]
# Containers whose text is long-form content, not UI chrome.
LONGFORM = [".academy-article-body", ".activity-rules", ".activity-rule-body", ".article-body", ".work-card",
            ".showcase-card", ".course-card p", ".rules-content", "[data-longform]"]
COLLECT = """(longform) => {
  const cjk = /[\\u3400-\\u9fff]/;
  const out = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const n = walker.currentNode, t = n.nodeValue.trim();
    if (!t || !cjk.test(t)) continue;
    const el = n.parentElement;
    if (!el || el.closest('script,style,#lang-select,[translate=no]')) continue;
    const r = el.getBoundingClientRect(), cs = getComputedStyle(el);
    if (cs.display === 'none' || cs.visibility === 'hidden' || (r.width === 0 && r.height === 0)) continue;
    if (el.closest('dialog') && !el.closest('dialog').open) continue;
    out.push({ text: t, longform: Boolean(el.closest(longform.join(','))) || t.length > 80 });
  }
  document.querySelectorAll('input[placeholder],textarea[placeholder]').forEach((el) => {
    if (cjk.test(el.placeholder) && el.offsetParent) out.push({ text: el.placeholder, longform: false, placeholder: true });
  });
  document.querySelectorAll('[title],[aria-label]').forEach((el) => {
    ['title', 'aria-label'].forEach((a) => { const v = el.getAttribute(a); if (v && cjk.test(v) && el.offsetParent) out.push({ text: v, longform: /^(ถูกใจ|Like) /.test(v) || Boolean(el.closest(longform.join(','))), attr: a }); });
  });
  return out;
}"""


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lang", default="th")
    ap.add_argument("--json", default="")
    ap.add_argument("--strict", action="store_true", help="exit 1 if any UI (non long-form) Chinese remains")
    ap.add_argument("--chrome", default=os.environ.get("CHROME_PATH") or shutil.which("google-chrome") or "")
    args = ap.parse_args()
    from playwright.sync_api import sync_playwright

    tmp = Path(tempfile.mkdtemp(prefix="libtv-i18n-"))
    port = free_port()
    env = {**os.environ, "STUDIO_DB": str(tmp / "s.db"), "STUDIO_ARTIFACTS": str(tmp / "a"), "PORT": str(port),
           "HOST": "127.0.0.1", "STUDIO_TOKEN": ""}
    server = subprocess.Popen([sys.executable, "-m", "server.app"], cwd=ROOT, env=env)
    base = f"http://127.0.0.1:{port}"
    found: dict[str, dict] = {}
    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(base + "/api/health", timeout=1)
                break
            except OSError:
                time.sleep(0.2)
        with sync_playwright() as pw:
            browser = pw.chromium.launch(executable_path=args.chrome or None, args=["--no-sandbox"])
            for width in (1366, 390):
                page = browser.new_page(viewport={"width": width, "height": 900})
                page.on("dialog", lambda d: d.dismiss())
                page.add_init_script(f"localStorage.setItem('libtv-replica:lang', '{args.lang}');")
                for route in ROUTES:
                    page.goto(base + route, wait_until="domcontentloaded")
                    page.wait_for_timeout(900)
                    for item in page.evaluate(COLLECT, LONGFORM):
                        found.setdefault(item["text"], {**item, "where": []})["where"].append(f"{route}@{width}")
                page.goto(base + "/", wait_until="domcontentloaded")
                page.wait_for_function("() => typeof saveProjects === 'function'")
                page.evaluate("""() => { const now = new Date().toISOString();
                  projects = [{ id: 'i18n', title: 'Demo', prompt: 'rain night', mode: 'canvas', model: 'SD2.5 Flash', status: 'draft',
                    aspectRatio: '9:16', createdAt: now, updatedAt: now,
                    storyboard: [{ id: 's1', scene: 'open', visual: 'door', shotSize: '中景', seconds: 3, note: 'line', reviewStatus: 'draft' }] }];
                  saveProjects(); }""")
                for call in DIALOGS:
                    try:
                        page.evaluate(f"async () => {{ closeDialog(); await new Promise(r => setTimeout(r, 50)); await {call}; }}")
                        page.wait_for_timeout(600)
                    except Exception as exc:  # noqa: BLE001
                        print(f"skip {call}: {exc}", file=sys.stderr)
                        continue
                    for item in page.evaluate(COLLECT, LONGFORM):
                        found.setdefault(item["text"], {**item, "where": []})["where"].append(f"{call}@{width}")
                page.close()
            browser.close()
    finally:
        server.terminate()
        server.wait(timeout=5)
        shutil.rmtree(tmp, ignore_errors=True)

    ui = sorted(k for k, v in found.items() if not v["longform"])
    longform = sorted(k for k, v in found.items() if v["longform"])
    report = {"lang": args.lang, "uiUntranslated": len(ui), "longformUntranslated": len(longform),
              "ui": {k: sorted(set(found[k]["where"]))[:4] for k in ui}, "longform": longform}
    if args.json:
        Path(args.json).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{args.lang}: {len(ui)} UI strings and {len(longform)} long-form strings still in Chinese")
    return 1 if args.strict and ui else 0


if __name__ == "__main__":
    raise SystemExit(main())
