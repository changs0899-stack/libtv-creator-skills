# -*- coding: utf-8 -*-
"""Run the same casting test across the three requested image models via AI Editor."""
import json, sys, time
from pathlib import Path

REPO = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(REPO))
from studio.adapters.ai_editor_client import AIEditorClient

REF_ID = "ref-agent-1796306870334-a93d04"
MODELS = ["nano-banana-21-fal", "seedream-v5-pro-fal", "gpt-image-2-fal-t2i"]
OUT = Path(__file__).parent / "model-tests"
OUT.mkdir(exist_ok=True)

c = AIEditorClient()
for model in MODELS:
    print("TEST", model, flush=True)
    t0 = time.time()
    try:
        result = c.call("project_generate_reference_image", {
            "referenceId": REF_ID,
            "model": model,
            "instruction": "Casting test: neutral expression, soft cinematic side light, face clearly visible, no accessories covering the face, vertical portrait.",
        })
        record = {"model": model, "seconds": round(time.time()-t0, 1), "result": result}
        print("OK", json.dumps(result, ensure_ascii=False)[:800], flush=True)
    except Exception as e:
        record = {"model": model, "seconds": round(time.time()-t0, 1), "error": repr(e)}
        print("ERROR", repr(e), flush=True)
    (OUT / f"{model}.json").write_text(json.dumps(record, ensure_ascii=False, indent=2), encoding="utf-8")
    if "key is missing" in json.dumps(record, ensure_ascii=False).lower():
        print("Provider key missing; remaining models use the same FAL route. Stop.", flush=True)
        break
