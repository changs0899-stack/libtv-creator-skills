import unittest
from unittest.mock import patch

from studio.adapters import fal_image


class FalPollingTests(unittest.TestCase):
    def test_transient_status_timeout_is_retried(self):
        responses = [
            {"request_id": "req-1", "status_url": "https://status", "response_url": "https://result"},
            TimeoutError("read timed out"),
            {"status": "COMPLETED"},
            {"video": {"url": "https://media.example/video.mp4"}},
        ]
        calls = []

        def fake_request(url, method="GET", payload=None, timeout=180):
            calls.append((url, method))
            value = responses.pop(0)
            if isinstance(value, Exception):
                raise value
            return value

        with patch.object(fal_image, "_request", side_effect=fake_request), patch.object(fal_image.time, "sleep"):
            result = fal_image.generate("fal-ai/test", "prompt", timeout_secs=30)
        self.assertEqual(result["request_id"], "req-1")
        self.assertIn("result", result)
        self.assertEqual(len(calls), 4)


if __name__ == "__main__":
    unittest.main()
