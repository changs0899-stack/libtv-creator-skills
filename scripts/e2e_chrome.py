#!/usr/bin/env python3
"""Run the local Chrome CDP end-to-end smoke test (requires Chrome + Node 22+)."""
from __future__ import annotations

import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CHROME = Path(os.environ.get("CHROME", r"C:\Program Files\Google\Chrome\Application\chrome.exe"))
def free_port() -> int:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        return int(sock.getsockname()[1])


PORT = int(os.environ.get("CDP_PORT") or free_port())
URL = os.environ.get("STUDIO_URL", "http://127.0.0.1:8787/")


def wait_http(url: str, timeout: float = 20) -> bool:
    deadline = time.time() + timeout
    while time.time() < deadline:
        try:
            with urllib.request.urlopen(url, timeout=2) as r:
                if r.status == 200:
                    return True
        except Exception:
            time.sleep(0.5)
    return False


def main() -> int:
    if not wait_http(URL + "api/health"):
        print(f"Studio server is not reachable at {URL}; run `python -m server.app` first.")
        return 2
    if not CHROME.exists():
        print(f"Chrome not found: {CHROME}")
        return 2
    profile = tempfile.mkdtemp(prefix="studio-e2e-")
    process = subprocess.Popen([
        str(CHROME), "--headless=new", "--disable-gpu", "--no-sandbox",
        f"--remote-debugging-port={PORT}", f"--user-data-dir={profile}", URL,
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        if not wait_http(f"http://127.0.0.1:{PORT}/json", 20):
            print("Chrome CDP did not start")
            return 3
        env = os.environ.copy()
        env["CDP_PORT"] = str(PORT)
        result = subprocess.run(["node", str(ROOT / "scripts" / "e2e_cdp.mjs")], env=env, text=True)
        return result.returncode
    finally:
        subprocess.run(["taskkill", "/PID", str(process.pid), "/T", "/F"],
                       capture_output=True, text=True)


if __name__ == "__main__":
    raise SystemExit(main())
