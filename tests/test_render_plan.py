import tempfile
import unittest
from pathlib import Path

from server.render import build_render_plan, build_srt


class RenderPlanTests(unittest.TestCase):
    def test_plan_resolution_duration_and_missing(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifacts = Path(tmp)
            (artifacts / "img1.png").write_bytes(b"png")
            project = {
                "id": "p1", "title": "Film", "aspectRatio": "9:16",
                "storyboard": [
                    {"id": "s1", "seconds": 4, "generatedImage": "/api/artifacts/img1.png", "reviewStatus": "approved"},
                    {"id": "s2", "seconds": 3},
                ],
            }
            plan = build_render_plan(project, artifacts)
            self.assertEqual((plan["width"], plan["height"]), (1080, 1920))
            self.assertEqual(plan["targetDurationSec"], 7)
            self.assertEqual(plan["missingShots"], [2])
            self.assertFalse(plan["ready"])
            self.assertEqual(plan["shots"][0]["localPath"], str(artifacts / "img1.png"))
            self.assertTrue(plan["shots"][0]["approved"])
            self.assertIn("scale=1080:1920", plan["shots"][0]["videoFilter"])
    def test_srt_timeline(self):
        project = {"storyboard": [
            {"seconds": 2, "note": "Hello"}, {"seconds": 3}, {"seconds": 4, "note": "World"},
        ]}
        srt = build_srt(project)
        self.assertIn("00:00:00,000 --> 00:00:02,000", srt)
        self.assertIn("00:00:05,000 --> 00:00:09,000", srt)
        self.assertIn("World", srt)

    def test_file_uri_is_accepted(self):
        with tempfile.TemporaryDirectory() as tmp:
            artifacts = Path(tmp)
            image = artifacts / "img.png"
            image.write_bytes(b"png")
            project = {"id": "p", "storyboard": [{"seconds": 1, "generatedImage": image.as_uri()}]}
            plan = build_render_plan(project, artifacts)
            self.assertEqual(plan["missingShots"], [])
            self.assertEqual(plan["shots"][0]["localPath"], str(image))


if __name__ == "__main__":
    unittest.main()
