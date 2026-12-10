#!/usr/bin/env python3
"""Functional end-to-end check of the production loop against a live server + worker.

Runs everything in a temp directory with a fake ComfyUI (no network, no keys):

  auth → upload media → project/storyboard → image.generate + video.generate (ComfyUI)
  → version write-back → review gate (409) → draft render → approve → final render
  (subtitles + narration/BGM mix) → final video write-back → cost accounting
  → backup export/import → 404 handling.

Exit code 0 only when every step passes. Writes a JSON report with --report.
Requires ffmpeg/ffprobe in PATH.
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
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
TOKEN = "e2e-" + os.urandom(8).hex()


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def ffmpeg(*args: str) -> None:
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", *args], check=True)


def ffprobe(path: Path) -> dict:
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                   "stream=codec_type,codec_name,width,height:format=duration",
                                   "-of", "json", str(path)], text=True)
    return json.loads(out)


class FakeComfy(BaseHTTPRequestHandler):
    media: dict[str, Path] = {}
    prompts: dict[str, dict] = {}

    def log_message(self, *args):
        return

    def _send(self, status: int, body: bytes, ctype: str = "application/json"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        prompt_id = f"pid{len(self.prompts) + 1}"
        self.prompts[prompt_id] = body["prompt"]
        self._send(200, json.dumps({"prompt_id": prompt_id}).encode())

    def do_GET(self):
        if self.path.startswith("/history/"):
            pid = self.path.rsplit("/", 1)[-1]
            kind = self.prompts[pid]["1"]["inputs"]["kind"]
            key = "gifs" if kind == "video" else "images"
            name = "clip.mp4" if kind == "video" else "frame.png"
            entry = {pid: {"status": {"status_str": "success", "completed": True},
                           "outputs": {"9": {key: [{"filename": name, "subfolder": "", "type": "output"}]}}}}
            return self._send(200, json.dumps(entry).encode())
        if self.path.startswith("/view"):
            name = "clip.mp4" if "clip.mp4" in self.path else "frame.png"
            return self._send(200, self.media[name].read_bytes(), "application/octet-stream")
        self._send(404, b"{}")


class Client:
    def __init__(self, base: str, token: str = TOKEN):
        self.base, self.token = base, token

    def call(self, method: str, path: str, body=None, raw: bytes | None = None, ctype: str = "application/json"):
        data = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
        headers = {"Content-Type": ctype}
        if self.token:
            headers["X-Studio-Token"] = self.token
        req = urllib.request.Request(self.base + path, data=data, method=method, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.status, json.loads(r.read() or b"{}")
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--report", default="")
    ap.add_argument("--keep", action="store_true")
    args = ap.parse_args()
    if not shutil.which("ffmpeg") or not shutil.which("ffprobe"):
        print("ffmpeg/ffprobe not found", file=sys.stderr)
        return 2

    tmp = Path(tempfile.mkdtemp(prefix="libtv-e2e-"))
    media = tmp / "media"
    media.mkdir()
    ffmpeg("-f", "lavfi", "-i", "color=c=0x8844cc:s=720x1280", "-frames:v", "1", str(media / "s1.png"))
    ffmpeg("-f", "lavfi", "-i", "testsrc=s=1280x720:d=3", "-pix_fmt", "yuv420p", str(media / "s2.mp4"))
    ffmpeg("-f", "lavfi", "-i", "color=c=0x228844:s=720x1280", "-frames:v", "1", str(media / "frame.png"))
    ffmpeg("-f", "lavfi", "-i", "testsrc2=s=720x1280:d=2", "-pix_fmt", "yuv420p", str(media / "clip.mp4"))
    ffmpeg("-f", "lavfi", "-i", "sine=f=440:d=3", str(media / "narration.wav"))
    ffmpeg("-f", "lavfi", "-i", "sine=f=220:d=20", str(media / "bgm.wav"))

    FakeComfy.media = {"frame.png": media / "frame.png", "clip.mp4": media / "clip.mp4"}
    comfy_port = free_port()
    comfy = ThreadingHTTPServer(("127.0.0.1", comfy_port), FakeComfy)
    threading.Thread(target=comfy.serve_forever, daemon=True).start()
    for kind in ("image", "video"):
        (tmp / f"{kind}.json").write_text(json.dumps(
            {"1": {"class_type": "Fake", "inputs": {"kind": kind, "text": "{{prompt}}", "seed": "{{seed}}",
                                                  "seconds": "{{seconds}}"}}}), encoding="utf-8")
    (tmp / "pricing.json").write_text(json.dumps({
        "image.generate": {"comfyui": 1.5}, "video.generate": {"comfyui_per_second": 2},
        "render.timeline": {"default": 0}}), encoding="utf-8")

    port = free_port()
    env = {**os.environ, "STUDIO_DB": str(tmp / "data" / "studio.db"), "STUDIO_ARTIFACTS": str(tmp / "data" / "artifacts"),
           "STUDIO_TOKEN": TOKEN, "PORT": str(port), "HOST": "127.0.0.1",
           "COMFYUI_URL": f"http://127.0.0.1:{comfy_port}", "COMFYUI_IMAGE_WORKFLOW": str(tmp / "image.json"),
           "COMFYUI_VIDEO_WORKFLOW": str(tmp / "video.json"), "STUDIO_PRICING": str(tmp / "pricing.json"),
           "PYTHONPATH": str(ROOT)}
    server = subprocess.Popen([sys.executable, "-m", "server.app"], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    worker = subprocess.Popen([sys.executable, "-m", "server.worker", "--loop", "--interval", "0.3"], cwd=ROOT, env=env,
                              stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    base = f"http://127.0.0.1:{port}"
    api = Client(base)
    steps: list[dict] = []

    def check(name: str, ok: bool, detail=None):
        steps.append({"step": name, "ok": bool(ok), "detail": detail})
        print(("PASS " if ok else "FAIL ") + name + (f"  {detail}" if detail and not ok else ""), flush=True)
        return ok

    def wait_task(task_id: str, timeout: float = 240) -> dict:
        deadline = time.time() + timeout
        while time.time() < deadline:
            _, tasks = api.call("GET", "/api/tasks")
            task = next((t for t in tasks.get("tasks", []) if t["id"] == task_id), None)
            if task and task["status"] in {"completed", "failed", "cancelled"}:
                return task
            time.sleep(0.4)
        return {"status": "timeout"}

    def project() -> dict:
        _, state = api.call("GET", "/api/state/projects")
        return (state.get("value") or [{}])[0]

    try:
        for _ in range(50):
            try:
                urllib.request.urlopen(base + "/api/health", timeout=1)
                break
            except OSError:
                time.sleep(0.2)
        status, _ = Client(base, token="").call("GET", "/api/tasks")
        check("auth: request without token is rejected (401)", status == 401, status)

        uploads = {}
        for name in ("s1.png", "s2.mp4", "narration.wav", "bgm.wav"):
            status, body = api.call("POST", f"/api/artifacts/upload?name={name}", raw=(media / name).read_bytes(),
                                    ctype="application/octet-stream")
            uploads[name] = body.get("artifactUrl")
        check("upload: images, video and audio stored as artifacts", all(uploads.values()), uploads)

        storyboard = [
            {"id": "a", "seconds": 2, "note": "สวัสดีครับ ที่รัก", "generatedImage": uploads["s1.png"], "reviewStatus": "approved"},
            {"id": "b", "seconds": 2, "note": "第二镜 中文字幕", "generatedVideo": uploads["s2.mp4"], "reviewStatus": "approved"},
            {"id": "c", "seconds": 2, "note": "ภาพสุดท้าย", "reviewStatus": "draft"},
        ]
        proj = {"id": "p1", "title": "E2E", "aspectRatio": "9:16", "storyboard": storyboard,
                "narrationUrl": uploads["narration.wav"], "soundtrackUrl": uploads["bgm.wav"],
                "updatedAt": "2026-01-01T00:00:00+00:00"}
        api.call("PUT", "/api/state/projects", {"value": [proj]})

        _, img = api.call("POST", "/api/tasks", {"kind": "image.generate", "status": "pending_provider",
                                                 "payload": {"prompt": "last frame", "projectId": "p1", "shotId": "c"}})
        _, disp = api.call("POST", f"/api/tasks/{img['task']['id']}/dispatch", {"provider": "comfyui"})
        done = wait_task(img["task"]["id"])
        shot_c = project()["storyboard"][2]
        check("image.generate via ComfyUI completes and writes image version back",
              done["status"] == "completed" and shot_c.get("generatedImage", "").startswith("/api/artifacts/")
              and len(shot_c.get("imageVersions", [])) == 1, done.get("result"))
        check("cost: image task priced from table", abs(float(done.get("cost") or 0) - 1.5) < 1e-6, done.get("cost"))

        _, vid = api.call("POST", "/api/tasks", {"kind": "video.generate", "status": "pending_provider",
                                                 "payload": {"prompt": "move", "projectId": "p1", "shotId": "c",
                                                             "seconds": 2, "image": shot_c.get("generatedImage")}})
        status, disp = api.call("POST", f"/api/tasks/{vid['task']['id']}/dispatch", {"provider": "comfyui"})
        check("dispatch: video.generate is accepted (executor registered)", status == 200, disp)
        done = wait_task(vid["task"]["id"])
        shot_c = project()["storyboard"][2]
        check("video.generate via ComfyUI completes and writes video version back",
              done["status"] == "completed" and shot_c.get("generatedVideo", "").startswith("/api/artifacts/")
              and len(shot_c.get("videoVersions", [])) == 1, done.get("result"))
        check("cost: video task priced per second", abs(float(done.get("cost") or 0) - 4) < 1e-6, done.get("cost"))

        status, body = api.call("POST", "/api/render", {"projectId": "p1"})
        check("review gate: render blocked while a shot is unapproved (409)",
              status == 409 and body.get("unapprovedShots") == [3], body)

        status, body = api.call("POST", "/api/render", {"projectId": "p1", "allowUnapproved": True})
        done = wait_task(body.get("task", {}).get("id", ""))
        p = project()
        check("draft render completes and is stored as draftVideo only",
              done["status"] == "completed" and done["result"].get("draft") and p.get("draftVideo") and not p.get("finalVideo"),
              done.get("result"))

        p["storyboard"][2]["reviewStatus"] = "approved"
        p["updatedAt"] = "2026-01-02T00:00:00+00:00"
        api.call("PUT", "/api/state/projects", {"value": [p]})
        status, body = api.call("POST", "/api/render", {"projectId": "p1"})
        done = wait_task(body.get("task", {}).get("id", ""))
        p = project()
        final = Path(done.get("result", {}).get("path", ""))
        info = ffprobe(final) if final.is_file() else {}
        streams = {s["codec_type"]: s for s in info.get("streams", [])}
        duration = float(info.get("format", {}).get("duration") or 0)
        check("final render: H.264 1080x1920 with AAC audio", streams.get("video", {}).get("codec_name") == "h264"
              and streams.get("video", {}).get("width") == 1080 and streams.get("audio", {}).get("codec_name") == "aac", info)
        check("final render: picture not truncated by shorter narration (6s)", abs(duration - 6) < 0.25, duration)
        check("final render: subtitles burned, narration + BGM mixed",
              done["result"].get("subtitleBurned") and done["result"].get("audioTracks") == ["narration", "bgm"], done.get("result"))
        check("final video written back to project", p.get("finalVideo") == done["result"].get("artifactUrl")
              and len(p.get("renderVersions", [])) == 2, p.get("renderVersions"))

        status, body = api.call("GET", "/api/publish-package/p1")
        check("publish gate: package blocked without saved kit / rights (409)",
              status == 409 and "publish kit not saved" in body.get("blockers", []), body)
        p = project()
        p["publishKit"] = {"title": "ที่รัก | AI", "caption": "เรื่องสั้น", "hashtags": "#Shorts",
                           "checks": {"rights": True, "subtitles": True, "safeZone": True, "cta": True}}
        p["updatedAt"] = "2026-01-03T00:00:00+00:00"
        api.call("PUT", "/api/state/projects", {"value": [p]})
        req = urllib.request.Request(base + "/api/publish-package/p1", headers={"X-Studio-Token": TOKEN})
        import io
        import zipfile
        with urllib.request.urlopen(req, timeout=60) as r:
            names = zipfile.ZipFile(io.BytesIO(r.read())).namelist()
        check("publish package ZIP has video, SRT, cover, caption, manifest",
              {"video.mp4", "subtitles.srt", "cover.jpg", "caption.txt", "manifest.json"} <= set(names), names)

        status, art = api.call("GET", "/api/render-plan/p1")
        check("render plan reports review/audio readiness", art.get("reviewReady") and art.get("ready"), art.get("missingAudio"))

        status, _ = api.call("POST", "/api/tasks/does-not-exist/retry", {})
        check("unknown task returns 404", status == 404, status)

        _, usage = api.call("GET", "/api/usage/summary")
        check("usage summary totals costs", abs(float(usage.get("totalCost") or 0) - 5.5) < 1e-6, usage.get("totalCost"))

        _, backup = api.call("GET", "/api/backup/export")
        check("backup export contains final video and tasks",
              backup.get("state", {}).get("projects", [{}])[0].get("finalVideo") and len(backup.get("tasks", [])) >= 4)
        from server.app import import_workspace, init_db, get_state
        fresh = tmp / "restore.db"
        init_db(fresh)
        counts = import_workspace(fresh, backup)
        check("backup imports into a fresh database",
              counts["tasks"] >= 4 and (get_state(fresh, "projects") or [{}])[0].get("finalVideo"), counts)
    finally:
        for proc in (worker, server):
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
        comfy.shutdown()
        if not args.keep:
            shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(s["ok"] for s in steps)
    report = {"schema": "libtv-pipeline-e2e/v1", "generatedAt": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
              "passed": passed, "total": len(steps), "ok": passed == len(steps) and len(steps) > 0, "steps": steps}
    if args.report:
        Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"{passed}/{len(steps)} steps passed")
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
