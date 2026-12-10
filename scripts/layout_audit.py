#!/usr/bin/env python3
"""Capture comparable layout metrics from official and local public routes.

Requires Playwright and Chrome. This is an optional visual QA tool, not part of
the unit-test suite: python scripts/layout_audit.py --out layout-audit.json
"""
from __future__ import annotations

import argparse, json
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

SELECTORS = ["body", ".sidebar", ".topbar", "main", "#public-page", ".public-hero", ".activity-grid", ".tutorial-grid", ".composer", ".gallery"]
JS = """(sels) => Object.fromEntries(sels.map(s => {
 const el=document.querySelector(s); if(!el) return [s,null];
 const r=el.getBoundingClientRect(), cs=getComputedStyle(el);
 return [s,{x:Math.round(r.x),y:Math.round(r.y),w:Math.round(r.width),h:Math.round(r.height),font:cs.fontSize,bg:cs.backgroundColor}];
}))"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--official", default="https://www.liblib.tv")
    ap.add_argument("--local", default="http://127.0.0.1:8787")
    ap.add_argument("--out", default="")
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    args = ap.parse_args()
    report = {"generatedAt": datetime.now(timezone.utc).isoformat(), "routes": {}}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome if Path(args.chrome).exists() else None, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 1366, "height": 900})
        for name, route in (("home", "/"), ("activity", "/activity"), ("academy", "/academy"), ("plugin", "/plugin"), ("desktop", "/desktop")):
            report["routes"][name] = {}
            for side, base in (("official", args.official), ("local", args.local)):
                try:
                    page.goto(base + route, wait_until="domcontentloaded", timeout=90000)
                    page.wait_for_timeout(5000 if side == "official" else 2500)
                    report["routes"][name][side] = page.evaluate(JS, SELECTORS)
                except Exception as exc:
                    report["routes"][name][side] = {"error": repr(exc)[:300]}
        browser.close()
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text, encoding="utf-8")
        print("saved", args.out)
    else:
        print(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
