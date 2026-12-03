"""Seed-VC singing conversion runner for the private JJLin library.

Auto-detects the local VoiceStudio Python/torch environment and the isolated
dependency directory used for Seed-VC. Weights and references stay local.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from pathlib import Path

DEFAULT_LIB = Path(r"D:\AI工具\DeepSeek文档\ai-film-studio\voice\jjlin")
DEFAULT_CKPT = DEFAULT_LIB / "models" / "jj-lin-svc-300.pth"
DEFAULT_CONFIG = DEFAULT_LIB / "config_dit_mel_seed_uvit_whisper_base_f0_44k.yml"
DEFAULT_TARGET = DEFAULT_LIB / "candidate-1.wav"
DEFAULT_ROOT = Path(r"D:\AI工具\DeepSeek文档\ai-film-studio\seed-vc")
DEFAULT_DEPS = Path(r"D:\AI工具\DeepSeek文档\ai-film-studio\seedvc-deps")
VOICESTUDIO_PY = Path(r"D:\AI工具\克隆声音\VoiceStudio\project\.venv\Scripts\python.exe")


def find_python() -> str:
    if os.environ.get("SEED_VC_PYTHON"):
        return os.environ["SEED_VC_PYTHON"]
    if VOICESTUDIO_PY.exists():
        return str(VOICESTUDIO_PY)
    return sys.executable


def build_command(source: Path, output: Path, checkpoint: Path = DEFAULT_CKPT,
                  config: Path = DEFAULT_CONFIG, target: Path = DEFAULT_TARGET,
                  steps: int = 30, semi_tone: int = 0, fp16: bool = True) -> list[str]:
    return [
        find_python(), "inference.py",
        "--source", str(source), "--target", str(target),
        "--checkpoint", str(checkpoint), "--config", str(config),
        "--output", str(output), "--diffusion-steps", str(steps),
        "--length-adjust", "1.0", "--inference-cfg-rate", "0.7",
        "--f0-condition", "True", "--auto-f0-adjust", "False",
        "--semi-tone-shift", str(semi_tone), "--fp16", "True" if fp16 else "False",
    ]


def runtime_env() -> dict[str, str]:
    env = os.environ.copy()
    deps = Path(os.environ.get("SEED_VC_DEPS", str(DEFAULT_DEPS)))
    if deps.exists():
        env["PYTHONPATH"] = str(deps) + (os.pathsep + env["PYTHONPATH"] if env.get("PYTHONPATH") else "")
    env["PYTHONIOENCODING"] = "utf-8"
    return env


def main() -> None:
    ap = argparse.ArgumentParser(description="Run a JJLin Seed-VC inference job")
    ap.add_argument("--source", required=True, help="clean vocal guide (language follows source)")
    ap.add_argument("--out", required=True, help="output directory")
    ap.add_argument("--seed-vc", default=os.environ.get("SEED_VC_ROOT", str(DEFAULT_ROOT)))
    ap.add_argument("--checkpoint", default=str(DEFAULT_CKPT))
    ap.add_argument("--config", default=str(DEFAULT_CONFIG))
    ap.add_argument("--target", default=str(DEFAULT_TARGET))
    ap.add_argument("--steps", type=int, default=30)
    ap.add_argument("--semi-tone", type=int, default=0)
    ap.add_argument("--run", action="store_true")
    args = ap.parse_args()

    source, out = Path(args.source), Path(args.out)
    ckpt, config, target = Path(args.checkpoint), Path(args.config), Path(args.target)
    missing = [str(p) for p in (source, ckpt, config, target) if not p.exists()]
    if missing:
        raise SystemExit("missing inputs: " + "; ".join(missing))
    root = Path(args.seed_vc)
    if args.run and not (root / "inference.py").exists():
        raise SystemExit("set --seed-vc / SEED_VC_ROOT to a checkout containing inference.py")

    cmd = build_command(source, out, ckpt, config, target, args.steps, args.semi_tone)
    print(" ".join(cmd))
    if args.run:
        out.mkdir(parents=True, exist_ok=True)
        raise SystemExit(subprocess.call(cmd, cwd=str(root), env=runtime_env()))


if __name__ == "__main__":
    main()
