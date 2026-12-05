import json
import re
import unittest

FAL_KEY_PATTERN = re.compile(r"fal_sk_[0-9a-f]{16,}:[0-9a-f]{16,}")
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class RepoSmokeTests(unittest.TestCase):
    def test_skill_frontmatter(self):
        skills = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertGreaterEqual(len(skills), 8)
        for path in skills:
            text = path.read_text(encoding="utf-8")
            self.assertTrue(text.startswith("---"), path)
            self.assertRegex(text, r"(?m)^name:\s*\S+", path)
            self.assertRegex(text, r"(?m)^description:\s*\S+", path)

    def test_project_schema(self):
        schema = json.loads((ROOT / "studio" / "project.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(schema["properties"]["schemaVersion"]["const"], "1.0")
        self.assertIn("shots", schema["required"])

    def test_components(self):
        data = json.loads((ROOT / "studio" / "components.json").read_text(encoding="utf-8"))
        ids = {c["id"] for c in data["components"]}
        self.assertIn("ai-video-production-editor", ids)
        self.assertIn("voicestudio", ids)
        self.assertIn("jjlin-seedvc", ids)

    def test_v3_timeline_and_audio_merge(self):
        timeline = json.loads((ROOT / "examples" / "bangkok-door" / "v3" / "timeline.json").read_text(encoding="utf-8"))
        parts = timeline["audio"]["parts"]
        self.assertEqual([p["id"] for p in parts], ["A", "B", "C"])
        self.assertEqual(parts[0]["start"], 0)
        self.assertEqual(parts[-1]["end"], 30)
        self.assertEqual(timeline["audio"]["mergedSeconds"], 30.0)
        self.assertEqual(timeline["production"]["videoNodesCreated"], 6)

    def test_no_secret_prefix_in_text_files(self):
        for path in ROOT.rglob("*"):
            if not path.is_file() or "__pycache__" in path.parts or ".git" in path.parts:
                continue
            if path.suffix.lower() not in {".py", ".md", ".json", ".txt", ".yml", ".yaml", ".srt", ".csv"}:
                continue
            text = path.read_text(encoding="utf-8", errors="ignore")
            self.assertIsNone(FAL_KEY_PATTERN.search(text), f"credential-shaped key in {path}")


if __name__ == "__main__":
    unittest.main()
