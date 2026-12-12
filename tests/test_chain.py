import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

FFMPEG = shutil.which("ffmpeg")


def make_clip(path: Path, color: str, seconds: float = 1.0):
    path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i",
                    f"color=c={color}:s=320x240:d={seconds}:r=30", "-pix_fmt", "yuv420p", str(path)], check=True)


def duration(path: Path) -> float:
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", str(path)],
                         capture_output=True, text=True, check=True).stdout
    return float(json.loads(out)["format"]["duration"])


@unittest.skipUnless(FFMPEG and shutil.which("ffprobe"), "ffmpeg required")
class ChainTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def fake_segments(self):
        calls = []
        colors = ["red", "green", "blue", "yellow"]

        def gen(seg_payload, seg_id):
            calls.append(seg_payload)
            path = self.dir / f"{seg_id}.mp4"
            make_clip(path, colors[len(calls) - 1])
            return {"path": str(path), "artifactUrl": f"/api/artifacts/{seg_id}.mp4"}
        return gen, calls

    def test_chain_feeds_last_frame_and_joins(self):
        from server.chain import run_chain
        gen, calls = self.fake_segments()
        payload = {"image": "https://example.com/first.png", "tailImage": "https://example.com/last.png",
                   "segments": [{"prompt": "a", "seconds": 1}, {"prompt": "b", "seconds": 1},
                                {"prompt": "c", "seconds": 1}]}
        result = run_chain(payload, "t1", self.dir, gen)
        self.assertEqual(calls[0]["image"], "https://example.com/first.png")
        self.assertTrue(calls[1]["image"].startswith("data:image/jpeg;base64,"))
        self.assertTrue(calls[2]["image"].startswith("data:image/jpeg;base64,"))
        self.assertNotIn("tail_image_url", calls[0]["input"])
        self.assertEqual(calls[2]["input"]["tail_image_url"], "https://example.com/last.png")
        self.assertEqual(result["seconds"], 3)
        self.assertEqual(len(result["segments"]), 3)
        self.assertAlmostEqual(duration(Path(result["path"])), 3.0, delta=0.2)

    def test_local_artifact_image_becomes_data_uri(self):
        from server.chain import resolve_image
        img = self.dir / "first.png"
        subprocess.run([FFMPEG, "-y", "-v", "error", "-f", "lavfi", "-i", "color=c=red:s=16x16",
                        "-frames:v", "1", str(img)], check=True)
        self.assertTrue(resolve_image("/api/artifacts/first.png", self.dir).startswith("data:image/png;base64,"))
        with self.assertRaises(FileNotFoundError):
            resolve_image("/api/artifacts/missing.png", self.dir)

    def test_validation(self):
        from server.chain import run_chain
        gen, _ = self.fake_segments()
        with self.assertRaises(ValueError):
            run_chain({"image": "https://x/y.png", "segments": []}, "t", self.dir, gen)
        with self.assertRaises(ValueError):
            run_chain({"segments": [{"prompt": "a"}]}, "t", self.dir, gen)
        with self.assertRaises(ValueError):
            run_chain({"image": "https://x/y.png", "segments": [{"prompt": ""}]}, "t", self.dir, gen)

    def test_worker_runs_chain_task_and_links_shot(self):
        from server.app import create_task, get_state, init_db, put_state
        from server.worker import run_once
        db = self.dir / "studio.db"
        init_db(db)
        put_state(db, "projects", [{"id": "p1", "storyboard": [{"id": "s1"}]}])
        create_task(db, "video.chain", {"provider": "fal", "projectId": "p1", "shotId": "s1",
                                        "image": "https://example.com/first.png",
                                        "segments": [{"prompt": "a", "seconds": 1}, {"prompt": "b", "seconds": 1}]})
        colors = iter(["red", "green"])

        def fake_fal_video(seg_payload, seg_id):
            path = self.dir / "artifacts" / f"{seg_id}.mp4"
            make_clip(path, next(colors))
            return {"path": str(path), "artifactUrl": f"/api/artifacts/{seg_id}.mp4"}
        with patch("server.worker.run_fal_video", side_effect=fake_fal_video), \
             patch("server.worker.ARTIFACT_DIR", self.dir / "artifacts"):
            result = run_once(db)
        self.assertEqual(result["status"], "completed", result["result"])
        self.assertEqual(result["cost"], 20.0)  # 10 credits/s * 2s
        shot = get_state(db, "projects")[0]["storyboard"][0]
        self.assertTrue(shot["generatedVideo"].endswith(".mp4"))


if __name__ == "__main__":
    unittest.main()
