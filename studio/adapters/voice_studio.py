"""VoiceStudio local TTS / voice-profile adapter.

Default backend: http://localhost:3900. No cloud calls are made by this module.
"""
from __future__ import annotations

import json
import uuid
import urllib.error
import urllib.request
import wave
from pathlib import Path
from typing import Any

BASE = "http://localhost:3900"


class VoiceStudioError(RuntimeError):
    pass


def _json(method: str, path: str, payload: dict | None = None) -> Any:
    data = json.dumps(payload, ensure_ascii=False).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method, headers={
        "Content-Type": "application/json", "Accept": "application/json"})
    try:
        with urllib.request.urlopen(req, timeout=180) as r:
            raw = r.read().decode("utf-8", "replace")
            return json.loads(raw) if raw.strip() else None
    except urllib.error.HTTPError as e:
        raise VoiceStudioError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:2500]}") from e


def list_profiles() -> Any:
    return _json("GET", "/profiles")


def create_profile(name: str, ref_audio: str | Path, ref_text: str = "",
                   language: str = "Auto", engine: str = "omnivoice") -> Any:
    audio = Path(ref_audio)
    boundary = "----creator" + uuid.uuid4().hex
    fields = {
        "name": name,
        "ref_text": ref_text,
        "language": language,
        "engine": engine,
        "kind": "clone",
    }
    body = bytearray()
    for key, value in fields.items():
        body.extend(f"--{boundary}\r\n".encode())
        body.extend(f'Content-Disposition: form-data; name="{key}"\r\n\r\n'.encode())
        body.extend(str(value).encode("utf-8"))
        body.extend(b"\r\n")
    body.extend(f"--{boundary}\r\n".encode())
    body.extend(
        f'Content-Disposition: form-data; name="ref_audio"; filename="{audio.name}"\r\n'.encode("utf-8"))
    body.extend(b"Content-Type: audio/wav\r\n\r\n")
    body.extend(audio.read_bytes())
    body.extend(b"\r\n")
    body.extend(f"--{boundary}--\r\n".encode())

    req = urllib.request.Request(BASE + "/profiles", data=bytes(body), method="POST", headers={
        "Content-Type": f"multipart/form-data; boundary={boundary}",
        "Accept": "application/json",
    })
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.loads(r.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        raise VoiceStudioError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:3000]}") from e


def speak(text: str, voice: str, out: str | Path, language: str = "th",
          speed: float = 1.0, duration: float | None = None) -> dict:
    payload: dict[str, Any] = {
        "model": "omnivoice",
        "voice": voice,
        "input": text,
        "language": language,
        "response_format": "wav",
        "speed": speed,
    }
    if duration:
        payload["duration"] = duration
    req = urllib.request.Request(
        BASE + "/v1/audio/speech",
        data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json", "Accept": "audio/wav"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            data = r.read()
            ctype = r.headers.get("Content-Type", "")
    except urllib.error.HTTPError as e:
        raise VoiceStudioError(f"HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:3000]}") from e
    if data[:4] != b"RIFF":
        raise VoiceStudioError(f"expected WAV, got {ctype}: {data[:1000]!r}")
    target = Path(out)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(data)
    with wave.open(str(target), "rb") as w:
        seconds = w.getnframes() / w.getframerate()
        rate = w.getframerate()
    return {"path": str(target), "seconds": round(seconds, 3), "rate": rate, "bytes": len(data)}


def main() -> None:
    import argparse
    ap = argparse.ArgumentParser(prog="voice-studio")
    sub = ap.add_subparsers(dest="command", required=True)
    sub.add_parser("profiles")
    sp = sub.add_parser("clone")
    sp.add_argument("--name", required=True)
    sp.add_argument("--ref", required=True)
    sp.add_argument("--ref-text", default="")
    sp.add_argument("--language", default="Auto")
    sp = sub.add_parser("speak")
    sp.add_argument("--text", required=True)
    sp.add_argument("--voice", default="demo0001")
    sp.add_argument("--out", required=True)
    sp.add_argument("--language", default="th")
    sp.add_argument("--speed", type=float, default=1.0)
    sp.add_argument("--duration", type=float, default=None)
    args = ap.parse_args()

    if args.command == "profiles":
        print(json.dumps(list_profiles(), ensure_ascii=False, indent=2))
    elif args.command == "clone":
        print(json.dumps(create_profile(args.name, args.ref, args.ref_text, args.language), ensure_ascii=False, indent=2))
    else:
        print(json.dumps(speak(args.text, args.voice, args.out, args.language, args.speed, args.duration), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
