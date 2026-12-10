import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from server.app import create_task, get_state, init_db, put_state
from server.worker import run_once


class WorkerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db = Path(self.tmp.name) / "studio.db"
        init_db(self.db)

    def tearDown(self):
        self.tmp.cleanup()

    def test_tts_task_completes(self):
        task = create_task(self.db, "tts.speak", {"text": "สวัสดี", "voice": "demo0001", "language": "th"})
        fake = {"path": "local.wav", "seconds": 1.2, "sampleRate": 24000}
        with patch("server.worker.synthesize_speech", return_value=fake):
            result = run_once(self.db)
        self.assertEqual(result["id"], task["id"])
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["result"]["seconds"], 1.2)
        self.assertIn("artifactUrl", result["result"])

    def test_seedvc_dispatch(self):
        task = create_task(self.db, "seedvc.convert", {"source": "guide-th.wav", "steps": 10})
        fake = {"artifactUrl": "/api/artifacts/x.wav", "seconds": 3.2}
        with patch("server.worker.run_seedvc", return_value=fake):
            result = run_once(self.db)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["result"]["seconds"], 3.2)

    def test_fal_image_task_completes_with_urls(self):
        put_state(self.db, "projects", [{"id": "p1", "storyboard": [{"id": "s1", "assetIds": []}]}])
        task = create_task(self.db, "image.generate", {
            "prompt": "door", "provider": "fal", "projectId": "p1", "shotId": "s1",
        })
        fake = {"request_id": "req1", "result": {"images": [{"url": "https://example.com/a.png"}]}}
        def fake_download(url, target):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"\xff\xd8\xfffake-jpeg")
            return 10
        with patch("studio.adapters.fal_image.generate", return_value=fake), \
             patch("studio.adapters.fal_image.download", side_effect=fake_download), \
             patch("server.worker.ARTIFACT_DIR", Path(self.tmp.name) / "artifacts"):
            result = run_once(self.db)
        self.assertEqual(result["id"], task["id"])
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["result"]["images"], ["https://example.com/a.png"])
        artifact = result["result"]["artifacts"][0]
        self.assertTrue(artifact["artifactUrl"].endswith(".jpg"))
        self.assertTrue(Path(artifact["path"]).is_file())
        projects = get_state(self.db, "projects")
        shot = projects[0]["storyboard"][0]
        self.assertEqual(shot["generationStatus"], "image_ready")
        self.assertEqual(shot["generatedImage"], artifact["artifactUrl"])
        self.assertEqual(len(shot["imageVersions"]), 1)
        self.assertEqual(shot["imageVersions"][0]["taskId"], task["id"])
        self.assertIn(task["id"], shot["assetIds"])

    def test_video_result_links_to_shot(self):
        put_state(self.db, "projects", [{"id": "p1", "storyboard": [{"id": "s1", "assetIds": []}]}])
        task = create_task(self.db, "video.generate", {"projectId": "p1", "shotId": "s1"})
        with patch("server.worker.run_task", return_value={"artifactUrl": "/api/artifacts/v.mp4"}):
            result = run_once(self.db)
        self.assertEqual(result["status"], "completed")
        shot = get_state(self.db, "projects")[0]["storyboard"][0]
        self.assertEqual(shot["generatedVideo"], "/api/artifacts/v.mp4")
        self.assertEqual(shot["generationStatus"], "video_ready")
        self.assertEqual(len(shot["videoVersions"]), 1)
        self.assertIn(task["id"], shot["assetIds"])

    def test_unknown_kind_fails(self):
        task = create_task(self.db, "music.compose", {"prompt": "test"})
        result = run_once(self.db)
        self.assertEqual(result["id"], task["id"])
        self.assertEqual(result["status"], "failed")
        self.assertIn("unsupported", result["result"]["error"])

    def test_video_without_provider_fails_clearly(self):
        create_task(self.db, "video.generate", {"prompt": "test"})
        result = run_once(self.db)
        self.assertEqual(result["status"], "failed")
        self.assertIn("fal or comfyui", result["result"]["error"])

    def test_fal_video_downloads_and_links(self):
        put_state(self.db, "projects", [{"id": "p1", "storyboard": [{"id": "s1"}]}])
        create_task(self.db, "video.generate", {"prompt": "go", "provider": "fal", "projectId": "p1",
                                                 "shotId": "s1", "seconds": 5})
        fake = {"request_id": "r", "result": {"video": {"url": "https://example.com/v.mp4"}}}
        def fake_download(url, target):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(b"mp4")
            return 3
        with patch("studio.adapters.fal_image.generate", return_value=fake), \
             patch("studio.adapters.fal_image.download", side_effect=fake_download), \
             patch("server.worker.ARTIFACT_DIR", Path(self.tmp.name) / "artifacts"):
            result = run_once(self.db)
        self.assertEqual(result["status"], "completed")
        self.assertEqual(result["result"]["videos"], ["https://example.com/v.mp4"])
        self.assertEqual(result["cost"], 50.0)  # default table: 10 credits/s * 5s
        shot = get_state(self.db, "projects")[0]["storyboard"][0]
        self.assertTrue(shot["generatedVideo"].endswith(".mp4"))

    def test_render_result_written_back(self):
        from server.worker import link_render_to_project
        put_state(self.db, "projects", [{"id": "p1", "storyboard": []}])
        link_render_to_project(self.db, {"id": "t1", "payload": {"projectId": "p1"}},
                               {"artifactUrl": "/api/artifacts/t1.mp4", "draft": False, "durationSec": 6})
        link_render_to_project(self.db, {"id": "t2", "payload": {"projectId": "p1"}},
                               {"artifactUrl": "/api/artifacts/t2.mp4", "draft": True})
        project = get_state(self.db, "projects")[0]
        self.assertEqual(project["finalVideo"], "/api/artifacts/t1.mp4")
        self.assertEqual(project["draftVideo"], "/api/artifacts/t2.mp4")
        self.assertEqual(len(project["renderVersions"]), 2)

    def test_interrupted_running_tasks_recovered(self):
        from server.app import update_task
        from server.worker import recover_interrupted
        task = create_task(self.db, "tts.speak", {"text": "x"})
        update_task(self.db, task["id"], "running")
        self.assertEqual(recover_interrupted(self.db), 1)
        from server.app import list_tasks
        self.assertEqual(list_tasks(self.db)[0]["status"], "failed")


if __name__ == "__main__":
    unittest.main()
