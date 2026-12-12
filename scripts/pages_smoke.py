#!/usr/bin/env python3
"""Smoke-test the deployed GitHub Pages site in real Chrome."""
from __future__ import annotations

import argparse, json
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="https://changs0899-stack.github.io/beymo-creator-skills")
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    report = {"generatedAt": datetime.now(timezone.utc).isoformat(), "base": args.base}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome if Path(args.chrome).exists() else None, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)[:200]))
        page.goto(args.base + "/desktop", wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(5000)
        report["desktopReleases"] = page.locator(".desktop-release-grid article").count()
        page.goto(args.base + "/", wait_until="domcontentloaded", timeout=90000)
        page.wait_for_timeout(4500)
        page.keyboard.press("Control+k")
        page.wait_for_timeout(400)
        report["commands"] = page.locator(".command-list button").count()
        report["workCards"] = page.locator(".work-card").count()
        report["pageErrors"] = errors
        browser.close()
    report["ok"] = report["desktopReleases"] >= 3 and report["commands"] >= 12 and report["workCards"] > 0 and not errors
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
    print(json.dumps({k: v for k, v in report.items() if k != "pageErrors"}, ensure_ascii=False))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
