#!/usr/bin/env python3
"""Apply two compatibility fixes to a local Plachtaa/seed-vc checkout.

1. BigVGAN: newer huggingface_hub no longer supplies proxies/resume_download.
2. inference.py: save with soundfile when torchaudio lacks torchcodec.

The changes are idempotent and stay in the third-party checkout.
"""
from __future__ import annotations

import argparse
import os
from pathlib import Path

DEFAULT_ROOT = Path(r"D:\AI工具\DeepSeek文档\ai-film-studio\seed-vc")


def patch_bigvgan(root: Path) -> bool:
    p = root / "modules" / "bigvgan" / "bigvgan.py"
    text = p.read_text(encoding="utf-8")
    original = text
    text = text.replace(
        "            proxies: Optional[Dict],\n            resume_download: bool,",
        "            proxies: Optional[Dict] = None,\n            resume_download: bool = False,",
    )
    text = text.replace("                proxies=proxies,\n", "")
    text = text.replace("                resume_download=resume_download,\n", "")
    if text != original:
        p.write_text(text, encoding="utf-8")
        return True
    return False


def patch_inference(root: Path) -> bool:
    p = root / "inference.py"
    text = p.read_text(encoding="utf-8")
    marker = 'torchaudio.save(os.path.join(args.output, f"vc_'
    if "SAVED: {out_wav}" in text or marker not in text:
        return False
    lines = text.splitlines(keepends=True)
    out = []
    changed = False
    for line in lines:
        if marker in line and "torchaudio.save" in line:
            indent = line[:len(line) - len(line.lstrip())]
            out.append(indent + 'out_wav = os.path.join(args.output, f"vc_{source_name}_{target_name}_{length_adjust}_{diffusion_steps}_{inference_cfg_rate}.wav")\n')
            out.append(indent + "import soundfile as sf\n")
            out.append(indent + "sf.write(out_wav, vc_wave.cpu().numpy().squeeze(), sr)\n")
            out.append(indent + 'print(f"SAVED: {out_wav}")\n')
            changed = True
        else:
            out.append(line)
    if changed:
        p.write_text("".join(out), encoding="utf-8")
    return changed


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=os.environ.get("SEED_VC_ROOT", str(DEFAULT_ROOT)))
    args = ap.parse_args()
    root = Path(args.root)
    if not (root / "inference.py").exists():
        raise SystemExit(f"Seed-VC checkout not found: {root}")
    print("bigvgan patched:", patch_bigvgan(root))
    print("inference patched:", patch_inference(root))
    print("done")


if __name__ == "__main__":
    main()
