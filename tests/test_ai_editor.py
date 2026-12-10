import json
import tempfile
import unittest
from pathlib import Path

from studio.adapters.ai_editor import export_project, from_editor_project


class AIEditorExportTests(unittest.TestCase):
    def test_unified_project_to_ai_editor(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            unified = {
                "schemaVersion": "1.0", "id": "p1", "title": "Test Film",
                "format": "social", "aspectRatio": "9:16",
                "script": {"sourceText": "script", "scenes": []},
                "characters": [{"id": "c1", "name": "Ming"}],
                "locations": [], "props": [],
                "shots": [{
                    "id": "s1", "index": 1, "durationSec": 4,
                    "visual": "Ming opens the door", "imagePrompt": "door scene",
                    "videoPrompt": "slow push", "referenceIds": ["c1"],
                    "dialogue": [{"speaker": "Ming", "text": "Hello"}],
                }],
            }
            src = root / "project.json"
            src.write_text(json.dumps(unified), encoding="utf-8")
            result = export_project(src, root / "ai-editor")
            self.assertEqual(result["shots"], 1)
            converted = json.loads((root / "ai-editor" / "project.json").read_text(encoding="utf-8"))
            self.assertEqual(converted["version"], 2)
            self.assertEqual(converted["name"], "Test Film")
            prompt = converted["projectHub"]["shotPrompts"][0]
            self.assertEqual(prompt["characters"], ["Ming"])
            self.assertEqual(prompt["motionPrompt"], "slow push")
            self.assertIn("Hello", prompt["voiceoverText"])
            roundtrip = from_editor_project(converted)
            self.assertEqual(roundtrip["title"], "Test Film")
            self.assertEqual(len(roundtrip["shots"]), 1)
            self.assertIn("door scene", roundtrip["shots"][0]["imagePrompt"])


if __name__ == "__main__":
    unittest.main()
