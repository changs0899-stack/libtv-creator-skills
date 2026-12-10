import json
import tempfile
import unittest
from pathlib import Path

from server.ffmpeg_render import audio_mix_command, render_project
from server.pricing import estimate_cost
from server.render import audio_tracks, build_render_plan
from studio.adapters.comfyui import collect_outputs, fill_workflow


class AudioAndGateTests(unittest.TestCase):
    def test_audio_tracks_roles(self):
        tracks = audio_tracks({"audioUrl": "/n.wav", "soundtrackUrl": "/b.mp3"})
        self.assertEqual([t["role"] for t in tracks], ["narration", "bgm"])
        self.assertEqual(tracks[0]["volume"], 1.0)
        self.assertEqual(tracks[1]["volume"], 0.35)
        self.assertEqual(audio_tracks({"narrationUrl": "/n.wav", "audioUrl": "/old.wav"})[0]["url"], "/n.wav")

    def test_mix_command_pads_and_ducks(self):
        cmd = audio_mix_command("ffmpeg", Path("v.mp4"), [
            {"role": "narration", "localPath": "n.wav", "volume": 1.0},
            {"role": "bgm", "localPath": "b.wav", "volume": 0.3}], 6.0, Path("o.mp4"))
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("apad", graph)
        self.assertIn("sidechaincompress", graph)
        self.assertIn("amix", graph)
        self.assertNotIn("-shortest", cmd)
        self.assertEqual(cmd[cmd.index("-t") + 1], "6.0")

    def test_unapproved_shots_block_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.png").write_bytes(b"x")
            project = {"id": "p", "storyboard": [{"seconds": 1, "generatedImage": "/api/artifacts/a.png",
                                                   "reviewStatus": "draft"}]}
            plan = build_render_plan(project, Path(tmp))
            self.assertEqual(plan["unapprovedShots"], [1])
            self.assertFalse(plan["reviewReady"])
            with self.assertRaisesRegex(ValueError, "not approved"):
                render_project(project, Path(tmp), Path(tmp) / "w", Path(tmp) / "o.mp4")

    def test_missing_audio_blocks_plan(self):
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "a.png").write_bytes(b"x")
            plan = build_render_plan({"soundtrackUrl": "/api/artifacts/none.mp3", "storyboard": [
                {"generatedImage": "/api/artifacts/a.png", "reviewStatus": "approved"}]}, Path(tmp))
            self.assertEqual(plan["missingAudio"], ["bgm"])
            self.assertFalse(plan["ready"])


class ComfyAndPricingTests(unittest.TestCase):
    def test_fill_workflow_keeps_types(self):
        wf = {"3": {"inputs": {"seed": "{{seed}}", "text": "a {{prompt}} b", "list": ["{{width}}"]}}}
        out = fill_workflow(wf, {"seed": 42, "prompt": "cat", "width": 720})
        self.assertEqual(out["3"]["inputs"]["seed"], 42)
        self.assertEqual(out["3"]["inputs"]["text"], "a cat b")
        self.assertEqual(out["3"]["inputs"]["list"], [720])

    def test_collect_outputs(self):
        entry = {"outputs": {"9": {"gifs": [{"filename": "a.mp4"}]}, "10": {"images": [{"filename": "b.png"}]}}}
        self.assertEqual([o["filename"] for o in collect_outputs(entry)], ["a.mp4", "b.png"])

    def test_estimate_cost(self):
        table = {"image.generate": {"default": 4, "fal-ai/x": 6}, "video.generate": {"default_per_second": 10}}
        self.assertEqual(estimate_cost("image.generate", {"model": "fal-ai/x"}, {"artifacts": [1, 2]}, table), 12)
        self.assertEqual(estimate_cost("image.generate", {}, {}, table), 4)
        self.assertEqual(estimate_cost("video.generate", {"seconds": 5}, {}, table), 50)
        self.assertEqual(estimate_cost("render.timeline", {}, {}, table), 0)

    def test_default_pricing_file_valid(self):
        table = json.loads((Path(__file__).resolve().parents[1] / "server" / "pricing.json").read_text(encoding="utf-8"))
        self.assertIn("video.generate", table)


if __name__ == "__main__":
    unittest.main()
