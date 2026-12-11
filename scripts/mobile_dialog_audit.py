#!/usr/bin/env python3
"""Check director, asset library and command palette at 390px.

Requires Playwright + Chrome:
  python scripts/mobile_dialog_audit.py --out replica/libtv-replica/mobile-audit/dialog-report.json
"""
from __future__ import annotations

import argparse, json
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright

JS = r"""() => {
  const d = document.querySelector('#app-dialog');
  const r = d.getBoundingClientRect();
  const offenders = [...d.querySelectorAll('*')].filter(e => {
    const b = e.getBoundingClientRect(), c = getComputedStyle(e);
    return b.width > 0 && c.display !== 'none' && (b.right > innerWidth + 2 || b.left < -2);
  }).slice(0, 12).map(e => ({ tag: e.tagName, cls: String(e.className || '').slice(0, 45) }));
  return { docScrollWidth: document.documentElement.scrollWidth,
           dialog: { x: Math.round(r.x), width: Math.round(r.width), scrollWidth: d.scrollWidth, clientWidth: d.clientWidth },
           offenders };
}"""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--base", default="http://127.0.0.1:8787")
    ap.add_argument("--chrome", default=r"C:\Program Files\Google\Chrome\Application\chrome.exe")
    ap.add_argument("--out", default="")
    args = ap.parse_args()
    report = {"generatedAt": datetime.now(timezone.utc).isoformat(), "viewport": "390x844", "dialogs": {}}
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=args.chrome if Path(args.chrome).exists() else None, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 390, "height": 844})
        page.goto(args.base, wait_until="domcontentloaded")
        page.wait_for_timeout(2500)
        page.evaluate("""() => { const now = new Date().toISOString();
          projects = [{ id:'mobile-audit', title:'Mobile', prompt:'x', mode:'canvas', model:'SD', aspectRatio:'9:16',
            createdAt:now, updatedAt:now, storyboard:[{ id:'s1', scene:'S1', visual:'v', seconds:3, movement:'push' }] }];
          openDirectorBoard('mobile-audit'); }""")
        page.wait_for_timeout(400)
        report["dialogs"]["director"] = page.evaluate(JS)
        page.evaluate("""() => { closeDialog(); uploadedAssets = [{ id:'a1', name:'long-asset-name-that-can-overflow.png',
          type:'image/png', size:1024, url:'', createdAt:new Date().toISOString() }]; openAssetLibrary(); }""")
        page.wait_for_timeout(300)
        report["dialogs"]["assets"] = page.evaluate(JS)
        page.evaluate("closeDialog(); openCommandPalette()")
        page.wait_for_timeout(300)
        report["dialogs"]["command"] = page.evaluate(JS)
        browser.close()
    report["ok"] = all(item["docScrollWidth"] == 390 and not item["offenders"] for item in report["dialogs"].values())
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text, encoding="utf-8")
        print("saved", args.out, "ok=", report["ok"])
    else:
        print(text)
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
