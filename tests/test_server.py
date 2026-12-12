import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

from server.app import create_server


class StudioServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        db = Path(self.tmp.name) / "studio.db"
        self.server = create_server("127.0.0.1", 0, db_path=db)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=3)
        self.tmp.cleanup()

    def request(self, path, method="GET", payload=None):
        data = json.dumps(payload).encode() if payload is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                    headers={"Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, r.read().decode("utf-8"), r.headers.get("Content-Type", "")
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode("utf-8"), e.headers.get("Content-Type", "")

    def test_desktop_release_proxy(self):
        from unittest.mock import patch
        with patch("server.desktop.fetch_release_manifest", return_value={"targets": [{"platform": "windows"}]}):
            status, body, _ = self.request("/api/desktop/releases")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["targets"][0]["platform"], "windows")

    def test_community_feed_proxy(self):
        from unittest.mock import patch
        with patch("server.community.fetch_feed_page", return_value={"page": 1, "items": [{"name": "Work"}]}):
            status, body, _ = self.request("/api/community/feed?page=1")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["items"][0]["name"], "Work")

    def test_provider_registry_has_no_secrets(self):
        from unittest.mock import patch
        with patch("server.providers.fal_key", return_value=""):
            status, body, _ = self.request("/api/providers")
        self.assertEqual(status, 200)
        payload = json.loads(body)
        self.assertGreaterEqual(len(payload["providers"]), 6)
        self.assertFalse(payload["secretsExposed"])
        self.assertNotIn("fal_sk_", body)

    def test_artifact_range_request(self):
        from unittest.mock import patch
        with tempfile.TemporaryDirectory() as tmp:
            artifact = Path(tmp) / "clip.mp4"
            artifact.write_bytes(bytes(range(200)))
            with patch("server.app.ARTIFACT_DIR", Path(tmp)):
                req = urllib.request.Request(self.base + "/api/artifacts/clip.mp4", headers={"Range": "bytes=10-19"})
                with urllib.request.urlopen(req, timeout=10) as response:
                    self.assertEqual(response.status, 206)
                    self.assertEqual(response.headers["Content-Range"], "bytes 10-19/200")
                    self.assertEqual(response.headers["Accept-Ranges"], "bytes")
                    self.assertEqual(response.read(), bytes(range(10, 20)))

    def test_ai_editor_integration_status(self):
        from unittest.mock import patch
        with patch("studio.adapters.ai_editor_client.AIEditorClient.__init__", return_value=None), \
             patch("studio.adapters.ai_editor_client.AIEditorClient.health",
                   return_value={"ok": True, "app": "ai-video-production-editor", "tools": 653}):
            status, body, _ = self.request("/api/integrations/ai-editor")
        self.assertEqual(status, 200)
        payload = json.loads(body)
        self.assertTrue(payload["connected"])
        self.assertEqual(payload["tools"], 653)

    def test_health_and_spa(self):
        status, body, _ = self.request("/api/health")
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["ok"])
        status, body, ctype = self.request("/academy")
        self.assertEqual(status, 200)
        self.assertIn("text/html", ctype)
        for route, marker in (("/beymo/", "beymo"), ("/libtv-studio/", "Framecraft Studio")):
            status, body, ctype = self.request(route)
            self.assertEqual(status, 200, route)
            self.assertIn("text/html", ctype)
            self.assertIn(marker, body)

    def test_progress_roundtrip(self):
        status, body, _ = self.request("/api/academy/progress", "POST", {"articleId": "a1", "done": True})
        self.assertEqual(status, 200)
        self.assertTrue(json.loads(body)["progress"]["done"])
        status, body, _ = self.request("/api/academy/progress")
        self.assertIn("a1", json.loads(body)["progress"])

    def test_catalog_and_pending_order(self):
        status, body, _ = self.request("/api/commerce/catalog")
        self.assertEqual(status, 200)
        self.assertFalse(json.loads(body)["paymentEnabled"])
        status, body, _ = self.request("/api/commerce/orders", "POST", {"itemId": "credits-100"})
        self.assertEqual(status, 201)
        order = json.loads(body)["order"]
        self.assertEqual(order["status"], "pending_payment")
        status, _, _ = self.request("/api/commerce/orders", "POST", {"itemId": "unknown"})
        self.assertEqual(status, 400)
    def test_app_state_and_task_queue(self):
        status, _, _ = self.request("/api/state/projects", "PUT", {"value": [{"id": "p1", "title": "Demo"}]})
        self.assertEqual(status, 200)
        status, body, _ = self.request("/api/state/projects")
        self.assertEqual(json.loads(body)["value"][0]["id"], "p1")

        status, body, _ = self.request("/api/tasks", "POST", {"kind": "image.generate", "payload": {"shot": 1}})
        self.assertEqual(status, 201)
        task = json.loads(body)["task"]
        self.assertEqual(task["status"], "queued")
        status, body, _ = self.request(f"/api/tasks/{task['id']}", "PATCH",
                                       {"status": "completed", "result": {"url": "local://image.png"}, "cost": 0.2})
        self.assertEqual(status, 200)
        updated = json.loads(body)["task"]
        self.assertEqual(updated["status"], "completed")
        self.assertEqual(updated["cost"], 0.2)
        status, body, _ = self.request("/api/tasks")
        self.assertEqual(json.loads(body)["tasks"][0]["id"], task["id"])
    def test_workspace_backup_export_import(self):
        self.request("/api/state/projects", "PUT", {"value": [{"id": "p1", "title": "Demo"}]})
        self.request("/api/academy/progress", "POST", {"articleId": "a1", "done": True})
        status, body, _ = self.request("/api/backup/export")
        self.assertEqual(status, 200)
        backup = json.loads(body)
        self.assertEqual(backup["format"], "libtv-full-workspace")
        self.assertEqual(backup["state"]["projects"][0]["id"], "p1")
        status, body, _ = self.request("/api/backup/import", "POST", {"backup": backup})
        self.assertEqual(status, 200)
        self.assertGreaterEqual(json.loads(body)["counts"]["state"], 1)

    def _render_project(self, review="approved"):
        from unittest.mock import patch
        art = Path(self.tmp.name) / "artifacts"
        art.mkdir(exist_ok=True)
        (art / "a.png").write_bytes(b"png")
        project = {"id": "p1", "storyboard": [{"id": "s1", "seconds": 2, "generatedImage": "/api/artifacts/a.png",
                                                "reviewStatus": review}]}
        self.request("/api/state/projects", "PUT", {"value": [project]})
        return patch("server.app.ARTIFACT_DIR", art)

    def test_render_endpoint_creates_queue_task(self):
        with self._render_project():
            status, body, _ = self.request("/api/render", "POST", {"projectId": "p1"})
        self.assertEqual(status, 201)
        task = json.loads(body)["task"]
        self.assertEqual(task["kind"], "render.timeline")
        self.assertEqual(task["status"], "queued")

    def test_render_blocked_until_review_approved(self):
        with self._render_project(review="rejected"):
            status, body, _ = self.request("/api/render", "POST", {"projectId": "p1"})
            self.assertEqual(status, 409)
            self.assertEqual(json.loads(body)["unapprovedShots"], [1])
            status, body, _ = self.request("/api/render", "POST", {"projectId": "p1", "allowUnapproved": True})
        self.assertEqual(status, 201)
        self.assertTrue(json.loads(body)["draft"])

    def test_render_missing_project_and_media(self):
        status, _, _ = self.request("/api/render", "POST", {"projectId": "nope"})
        self.assertEqual(status, 404)
        self.request("/api/state/projects", "PUT", {"value": [{"id": "p2", "storyboard": [{"seconds": 2}]}]})
        status, body, _ = self.request("/api/render", "POST", {"projectId": "p2"})
        self.assertEqual(status, 409)
        self.assertEqual(json.loads(body)["missingShots"], [1])

    def test_unknown_task_actions_return_404(self):
        for action in ("retry", "cancel"):
            status, _, _ = self.request(f"/api/tasks/missing/{action}", "POST", {})
            self.assertEqual(status, 404)
        status, _, _ = self.request("/api/tasks/missing/dispatch", "POST", {})
        self.assertEqual(status, 404)

    def test_artifact_upload_roundtrip(self):
        from unittest.mock import patch
        art = Path(self.tmp.name) / "artifacts"
        with patch("server.app.ARTIFACT_DIR", art):
            req = urllib.request.Request(self.base + "/api/artifacts/upload?name=../../evil%20name.wav",
                                         data=b"RIFFdata", method="POST",
                                         headers={"Content-Type": "audio/wav"})
            with urllib.request.urlopen(req, timeout=10) as r:
                body = json.loads(r.read())
            url = body["artifactUrl"]
            self.assertTrue(url.startswith("/api/artifacts/up_") and url.endswith(".wav"))
            self.assertNotIn("..", url)
            status, data, ctype = self.request(url)
        self.assertEqual(status, 200)
        self.assertEqual(ctype, "audio/wav")
        req = urllib.request.Request(self.base + "/api/artifacts/upload?name=x.exe", data=b"MZ", method="POST")
        with self.assertRaises(urllib.error.HTTPError) as ctx:
            urllib.request.urlopen(req, timeout=10)
        self.assertEqual(ctx.exception.code, 400)

    def test_pending_provider_task_not_claimed(self):
        from server.worker import run_once
        status, body, _ = self.request("/api/tasks", "POST", {
            "kind": "image.generate", "status": "pending_provider",
            "payload": {"projectId": "p1", "shotIndex": 1},
        })
        self.assertEqual(status, 201)
        self.assertEqual(json.loads(body)["task"]["status"], "pending_provider")
        self.assertIsNone(run_once(Path(self.tmp.name) / "studio.db"))
        status, body, _ = self.request("/api/usage/summary")
        self.assertEqual(json.loads(body)["pending_provider"], 1)

    def test_task_retry_cancel_and_cost(self):
        from server.app import update_task
        db = Path(self.tmp.name) / "studio.db"
        status, body, _ = self.request("/api/tasks", "POST", {"kind": "tts.speak", "payload": {"text": "x"}})
        task_id = json.loads(body)["task"]["id"]
        update_task(db, task_id, "failed", {"error": "boom"})
        status, body, _ = self.request(f"/api/tasks/{task_id}/retry", "POST", {})
        self.assertEqual(json.loads(body)["task"]["status"], "queued")
        status, body, _ = self.request(f"/api/tasks/{task_id}/cancel", "POST", {})
        self.assertEqual(json.loads(body)["task"]["status"], "cancelled")
        status, body, _ = self.request(f"/api/tasks/{task_id}", "PATCH", {"cost": 1.25})
        updated = json.loads(body)["task"]
        self.assertEqual(updated["status"], "cancelled")
        self.assertEqual(updated["cost"], 1.25)
        status, _, _ = self.request(f"/api/tasks/{task_id}/retry", "POST", {})
        self.assertEqual(status, 400)

    def test_video_dispatch_queues_for_executor(self):
        status, body, _ = self.request("/api/tasks", "POST", {
            "kind": "video.generate", "status": "pending_provider", "payload": {"prompt": "x"},
        })
        task_id = json.loads(body)["task"]["id"]
        status, body, _ = self.request(f"/api/tasks/{task_id}/dispatch", "POST", {"provider": "comfyui"})
        self.assertEqual(status, 200)
        task = json.loads(body)["task"]
        self.assertEqual(task["status"], "queued")
        self.assertEqual(task["payload"]["provider"], "comfyui")


    def test_dispatch_pending_task(self):
        from unittest.mock import patch
        status, body, _ = self.request("/api/tasks", "POST", {
            "kind": "image.generate", "status": "pending_provider", "payload": {"prompt": "x"},
        })
        task_id = json.loads(body)["task"]["id"]
        with patch("server.providers.fal_key", return_value="test-key"):
            status, body, _ = self.request(f"/api/tasks/{task_id}/dispatch", "POST", {"provider": "fal"})
        self.assertEqual(status, 200)
        task = json.loads(body)["task"]
        self.assertEqual(task["status"], "queued")
        self.assertEqual(task["payload"]["provider"], "fal")

    def test_usage_summary(self):
        from server.app import update_task
        t1 = self.request("/api/tasks", "POST", {"kind": "tts.speak", "payload": {"text": "x"}})
        task1 = json.loads(t1[1])["task"]
        update_task(Path(self.tmp.name) / "studio.db", task1["id"], "completed", {"seconds": 3.5}, 0.2)
        t2 = self.request("/api/tasks", "POST", {"kind": "seedvc.convert", "payload": {}})
        task2 = json.loads(t2[1])["task"]
        update_task(Path(self.tmp.name) / "studio.db", task2["id"], "failed", {"error": "x"}, 0)
        status, body, _ = self.request("/api/usage/summary")
        usage = json.loads(body)
        self.assertEqual(usage["total"], 2)
        self.assertEqual(usage["completed"], 1)
        self.assertEqual(usage["failed"], 1)
        self.assertEqual(usage["audioSeconds"], 3.5)
        self.assertEqual(usage["totalCost"], 0.2)

    def test_client_error_reporting(self):
        status, _, _ = self.request("/api/client-errors", "POST", {"message": "boom", "stack": "trace"})
        self.assertEqual(status, 202)
        status, body, _ = self.request("/api/client-errors")
        errors = json.loads(body)["errors"]
        self.assertEqual(errors[0]["message"], "boom")

    def test_asset_metadata_crud(self):
        asset = {"id": "a1", "name": "ref.png", "type": "image/png", "size": 1234, "createdAt": "2026-12-06T00:00:00Z"}
        status, _, _ = self.request("/api/assets", "POST", asset)
        self.assertEqual(status, 201)
        status, body, _ = self.request("/api/assets")
        self.assertEqual(json.loads(body)["assets"][0]["name"], "ref.png")
        status, _, _ = self.request("/api/assets/a1", "DELETE")
        self.assertEqual(status, 200)
        status, body, _ = self.request("/api/assets")
        self.assertEqual(json.loads(body)["assets"], [])


class StudioAuthTests(unittest.TestCase):
    def setUp(self):
        from unittest.mock import patch
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict("os.environ", {"STUDIO_TOKEN": "secret-token"})
        self.env.start()
        self.server = create_server("127.0.0.1", 0, db_path=Path(self.tmp.name) / "studio.db")
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f"http://127.0.0.1:{self.server.server_port}"

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.env.stop()
        self.tmp.cleanup()

    def status(self, path, headers=None):
        req = urllib.request.Request(self.base + path, headers=headers or {})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_token_required_for_api(self):
        self.assertEqual(self.status("/api/health"), 200)
        self.assertEqual(self.status("/"), 200)
        self.assertEqual(self.status("/api/backup/export"), 401)
        self.assertEqual(self.status("/api/tasks", {"X-Studio-Token": "wrong"}), 401)
        self.assertEqual(self.status("/api/tasks", {"X-Studio-Token": "secret-token"}), 200)
        self.assertEqual(self.status("/api/tasks", {"Authorization": "Bearer secret-token"}), 200)
        self.assertEqual(self.status("/api/tasks", {"Cookie": "studio_token=secret-token"}), 200)

    def test_refuses_public_bind_without_token(self):
        import os
        import subprocess
        import sys
        env = {k: v for k, v in os.environ.items() if k != "STUDIO_TOKEN"}
        env.update({"HOST": "0.0.0.0", "PORT": "0", "STUDIO_DB": str(Path(self.tmp.name) / "x.db")})
        root = Path(__file__).resolve().parents[1]
        done = subprocess.run([sys.executable, "-m", "server.app"], cwd=root, env=env,
                              capture_output=True, text=True, timeout=20)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("STUDIO_TOKEN", done.stderr)


if __name__ == "__main__":
    unittest.main()
