"""Seed-VC singing conversion command builder/runner for the JJLin library.

Weights and reference audio stay local and are never uploaded to the code repo.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

DEFAULT_LIB = Path(r"D:\AI工具\DeepSeek文档\ai-film-studio\voice\jjlin")
DEFAULT_CKPT = DEFAULT_LIB / "models" / "jj-lin-svc-300.pth"
DEFAULT_CONFIG = DEFAULT_LIB / "config_dit_mel_seed_uvit_whisper_base_f0_44k.yml"
DEFAULT_TARGET = DEFAULT_LIB / "candidate-1.wav"


def build_command(source: Path, output: Path, seed_vc_root: Path,
                  checkpoint: Path = DEFAULT_CKPT, config: Path = DEFAULT_CONFIG,
                  target: Path = DEFAULT_TARGET, steps: int = 30,
                  semi_tone: int = 0, fp16: bool = True) -> list[str]:
    python = os.environ.get("SEED_VC_PYTHON", sys.executable)
    return [
        python, "inference.py",
        "--source", str(source),
        "--target", str(target),
        "--checkpoint", str(checkpoint),
        "--config", str(config),
        "--output", str(output),
        "--diffusion-steps", str(steps),
        "--length-adjust", "1.0",
        "--inference-cfg-rate", "0.7",
        "--f0-condition", "True",
        "--auto-f0-adjust", "False",
        "--semi-tone-shift", str(semi_tone),
        "--fp16", "True" if fp16 else "False",
    ]


def main() -> None:
    ap = argparse.ArgumentParser(description="Run or print a JJLin Seed-VC inference command")
    ap.add_argument("--source", required=True, help="clean singing guide vocal (Thai or other language)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--seed-vc", default=os.environ.get("SEED_VC_ROOT", ""))
    ap.add_argument("--checkpoint", default=str(DEFAULT_CKPT))
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--target", default=str(DEFAULT_TARGET))
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--semi-tone", type=int, default=0)
    ap.add_argument("--run", action="store_true")
    args = ap.parse_args()

    source = Path(args.source)
    out = Path(args.out)
    ckpt, config, target = Path(args.checkpoint), Path(args.config), Path(args.target)
    missing = [str(p) for p in (source, ckpt, config, target) if not p.exists()]
    if missing:
        raise SystemExit("missing inputs: " + "; ".join(missing))

    root = Path(args.seed_vc) if args.seed_vc else None
    if args.run and (not root or not (root / "inference.py").exists()):
        raise SystemExit("set --seed-vc to a checkout containing inference.py")
    cmd = build_command(source, out, root or Path("."), ckpt, config, target, args.steps, args.semi_tone)
    print(" ".join(cmd))
    if args.run:
        import subprocess
        out.mkdir(parents=True, exist_ok=True)
        raise SystemExit(subprocess.call(cmd, cwd=str(root)))


if __name__ == "__main__":
    main()
