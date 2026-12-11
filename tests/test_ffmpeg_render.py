import tempfile
import unittest
from pathlib import Path

from server.ffmpeg_render import audio_mix_command, segment_command, subtitle_filter
from server.render import build_render_plan


class FFmpegCommandTests(unittest.TestCase):
    def test_image_segment_command(self):
        shot = {
            "kind": "image", "localPath": "a.png", "durationSec": 3,
            "videoFilter": "scale=1080:1920,fps=30,format=yuv420p",
        }
        cmd = segment_command("ffmpeg", shot, Path("out.mp4"), 30)
        self.assertIn("-loop", cmd)
        self.assertIn("1", cmd)
        self.assertIn("libx264", cmd)
        self.assertIn("yuv420p", cmd)
        self.assertEqual(cmd[-1], "out.mp4")

    def test_ken_burns_filter(self):
        shot = {"kind": "image", "localPath": "a.png", "durationSec": 2, "kenBurns": "zoom_in",
                "width": 1080, "height": 1920, "videoFilter": "scale=1080:1920,fps=30,format=yuv420p"}
        cmd = segment_command("ffmpeg", shot, Path("out.mp4"), 30)
        vf = cmd[cmd.index("-vf") + 1]
        self.assertIn("zoompan=", vf)
        self.assertIn("d=60", vf)
        self.assertNotIn("-loop", cmd)

    def test_audio_fade_filters(self):
        tracks = [{"role": "narration", "localPath": "a.wav", "volume": 1.0, "fadeIn": 0.2, "fadeOut": 0.3}]
        cmd = audio_mix_command("ffmpeg", Path("video.mp4"), tracks, 3.0, Path("out.mp4"))
        graph = cmd[cmd.index("-filter_complex") + 1]
        self.assertIn("afade=t=in:st=0:d=0.200", graph)
        self.assertIn("afade=t=out:st=2.700:d=0.300", graph)

    def test_subtitle_style_filter(self):
        text = subtitle_filter({"subtitleStyle": {"fontSize": 28, "position": "top", "outline": 3}})
        self.assertIn("FontSize=28", text)
        self.assertIn("Alignment=8", text)
        self.assertIn("Outline=3", text)

    def test_color_look_filter(self):
        shot = {"kind": "image", "localPath": "a.png", "durationSec": 3, "look": "cinematic",
                "videoFilter": "scale=1080:1920,fps=30,format=yuv420p"}
        cmd = segment_command("ffmpeg", shot, Path("out.mp4"), 30)
        vf = cmd[cmd.index("-vf") + 1]
        self.assertIn("eq=contrast=1.08:saturation=0.92", vf)

    def test_video_speed_filter(self):
        shot = {"kind": "video", "localPath": "in.mp4", "durationSec": 3, "speed": 2,
                "videoFilter": "scale=1080:1920,fps=30,format=yuv420p"}
        cmd = segment_command("ffmpeg", shot, Path("out.mp4"), 30)
        vf = cmd[cmd.index("-vf") + 1]
        self.assertIn("setpts=PTS/2.000", vf)

    def test_fade_filter(self):
        shot = {"kind": "image", "localPath": "a.png", "durationSec": 3, "transition": "fade",
                "videoFilter": "scale=1080:1920,fps=30,format=yuv420p"}
        cmd = segment_command("ffmpeg", shot, Path("out.mp4"), 30)
        vf = cmd[cmd.index("-vf") + 1]
        self.assertIn("fade=t=in", vf)
        self.assertIn("fade=t=out", vf)

    def test_video_trim_start(self):
        shot = {"kind": "video", "localPath": "in.mp4", "durationSec": 3, "trimStart": 2.5,
                "videoFilter": "scale=1080:1920,fps=30,format=yuv420p"}
        cmd = segment_command("ffmpeg", shot, Path("out.mp4"), 30)
        self.assertIn("-ss", cmd)
        self.assertEqual(cmd[cmd.index("-ss") + 1], "2.5")

    def test_missing_media_blocks_render(self):
        with tempfile.TemporaryDirectory() as tmp:
            plan = build_render_plan({"id": "p", "aspectRatio": "9:16", "storyboard": [{"seconds": 2}]}, Path(tmp))
            self.assertFalse(plan["ready"])
            self.assertEqual(plan["missingShots"], [1])


if __name__ == "__main__":
    unittest.main()
