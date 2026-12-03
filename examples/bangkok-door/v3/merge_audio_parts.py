# -*- coding: utf-8 -*-
"""Join A/B/C PCM WAV parts without re-encoding and verify duration."""
import json, wave
from pathlib import Path

HERE = Path(__file__).parent
AUDIO = Path(r"D:\AI工具\DeepSeek文档\ai-film-studio\projects\bangkok-v3-assets\audio")
OUT = HERE / "merged-master.wav"
parts = [AUDIO / f"part-{x}.wav" for x in "ABC"]

params = None
frames = []
for p in parts:
    with wave.open(str(p), "rb") as w:
        current = (w.getnchannels(), w.getsampwidth(), w.getframerate())
        if params is None:
            params = current
        elif current != params:
            raise SystemExit(f"format mismatch: {p} {current} != {params}")
        frames.append(w.readframes(w.getnframes()))

with wave.open(str(OUT), "wb") as w:
    w.setnchannels(params[0]); w.setsampwidth(params[1]); w.setframerate(params[2])
    for raw in frames:
        w.writeframes(raw)

with wave.open(str(OUT), "rb") as w:
    seconds = w.getnframes() / w.getframerate()
report = {"file": str(OUT), "seconds": round(seconds, 3), "parts": [p.name for p in parts],
          "format": {"channels": params[0], "sampleWidth": params[1], "sampleRate": params[2]}}
(HERE / "audio-merge-report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=2))
