#!/usr/bin/env python3
"""Launch headless Chrome and run the 390px responsive route audit."""
import os, subprocess, tempfile, time, urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHROME = Path(os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe"))
PORT = 9226

def wait(url, timeout=20):
    end = time.time() + timeout
    while time.time() < end:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200: return True
        except Exception: time.sleep(0.5)
    return False

profile = tempfile.mkdtemp(prefix="responsive-audit-")
proc = subprocess.Popen([str(CHROME), "--headless=new", "--disable-gpu", "--no-sandbox",
                         f"--remote-debugging-port={PORT}", f"--user-data-dir={profile}", "about:blank"],
                        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
try:
    if not wait(f"http://127.0.0.1:{PORT}/json"):
        raise SystemExit("Chrome CDP failed")
    env = os.environ.copy()
    env["CDP_PORT"] = str(PORT)
    env["AUDIT_OUT"] = str(ROOT / "replica" / "libtv-replica" / "mobile-audit")
    raise SystemExit(subprocess.run(["node", str(ROOT / "scripts" / "responsive_cdp.mjs")], env=env).returncode)
finally:
    subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
