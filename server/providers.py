"""Provider capability registry. Only reports presence of configuration, never secrets."""
from __future__ import annotations

import os
import shutil
from datetime import datetime, timezone

from studio.adapters.fal_image import fal_key


def provider_status() -> dict:
    try:
        fal_configured = bool(fal_key())
    except Exception:
        fal_configured = False
    providers = [
        {
            "id": "fal", "label": "FAL", "configured": fal_configured,
            "kinds": ["image.generate", "video.generate", "video.chain"],
            "models": ["nano-banana-2.1", "seedream-5-pro", "gpt-image-2.5-flare"],
            "executable": True,
            "note": "key present; billing and model access are verified only on execution",
        },
        {
            "id": "ffmpeg", "label": "FFmpeg render", "configured": bool(shutil.which("ffmpeg") or os.environ.get("FFMPEG_PATH")),
            "kinds": ["render.timeline"], "mode": "local", "executable": True,
        },
        {
            "id": "ark", "label": "BytePlus / 火山方舟",
            "configured": bool(os.environ.get("ARK_API_KEY")),
            "kinds": ["image.generate", "video.generate"], "models": ["seedream", "seedance"],
            "executable": False, "note": "key detection only; route via FAL or ComfyUI",
        },
        {
            "id": "gemini", "label": "Google Gemini / Imagen",
            "configured": bool(os.environ.get("GEMINI_API_KEY")),
            "kinds": ["image.generate", "review"], "models": ["imagen", "gemini"],
            "executable": False, "note": "key detection only",
        },
        {
            "id": "openai", "label": "OpenAI",
            "configured": bool(os.environ.get("OPENAI_API_KEY")),
            "kinds": ["image.generate", "text"], "models": ["gpt-image"],
            "executable": False, "note": "key detection only",
        },
        {
            "id": "comfyui", "label": "ComfyUI",
            "configured": bool(os.environ.get("COMFYUI_URL")),
            "kinds": ["image.generate", "video.generate"], "models": ["local-workflow"],
            "executable": True, "workflows": {
                "image": bool(os.environ.get("COMFYUI_IMAGE_WORKFLOW")),
                "video": bool(os.environ.get("COMFYUI_VIDEO_WORKFLOW"))},
        },
        {
            "id": "voicestudio", "label": "VoiceStudio", "configured": True,
            "kinds": ["tts.speak"], "mode": "local", "executable": True, "note": "worker calls localhost:3900",
        },
        {
            "id": "seedvc", "label": "Seed-VC", "configured": True,
            "kinds": ["seedvc.convert"], "mode": "local", "executable": True, "note": "requires local checkout and checkpoint",
        },
    ]
    return {
        "providers": providers,
        "generatedAt": datetime.now(timezone.utc).isoformat(),
        "secretsExposed": False,
    }
