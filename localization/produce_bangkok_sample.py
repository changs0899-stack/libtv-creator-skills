"""Produce the Bangkok Door vertical animatic: storyboard art + Thai TTS + music + MP4.

This is a deterministic local pipeline. Cloud image/video providers can replace
the generated storyboard plates later without changing timing, subtitles or audio.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import random
import subprocess
import sys
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
PROJECT = REPO / "examples" / "bangkok-door"
BUILD = PROJECT / "build"
sys.path.insert(0, str(REPO))

FFMPEG = Path(os.environ.get(
    "FFMPEG",
    r"D:\AI工具\DeepSeek文档\ai-film-studio\ai-video-production-editor\node_modules\ffmpeg-static\ffmpeg.exe",
))
FONT = r"C:\Windows\Fonts\LeelawUI.ttf"
W, H = 720, 1280
SR = 44100


def fnt(size: int):
    return ImageFont.truetype(FONT, size) if Path(FONT).exists() else ImageFont.load_default()


def lerp(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


def gradient(top=(6, 14, 25), bottom=(16, 35, 48)):
    img = Image.new("RGB", (W, H), top)
    d = ImageDraw.Draw(img)
    for y in range(H):
        d.line([(0, y), (W, y)], fill=lerp(top, bottom, y / H))
    return img.convert("RGBA")


def glow(img, xy, radius, color, alpha=150):
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x, y = xy
    d.ellipse([x-radius, y-radius, x+radius, y+radius], fill=color + (alpha,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(radius * 0.45)))


def rain(img, seed, count=120):
    rnd = random.Random(seed)
    d = ImageDraw.Draw(img, "RGBA")
    for _ in range(count):
        x, y = rnd.randint(-40, W + 40), rnd.randint(0, H)
        n = rnd.randint(12, 42)
        d.line([(x, y), (x - 7, y + n)], fill=(170, 205, 230, rnd.randint(25, 65)), width=1)


def man(d, x, y, s=1.0, umbrella=True):
    d.line([(x-13*s, y+85*s), (x-19*s, y+165*s)], fill=(7, 11, 16, 255), width=int(12*s))
    d.line([(x+12*s, y+85*s), (x+20*s, y+165*s)], fill=(7, 11, 16, 255), width=int(12*s))
    d.polygon([(x-32*s, y-12*s), (x+32*s, y-12*s), (x+43*s, y+98*s), (x-43*s, y+98*s)], fill=(12, 17, 23, 255))
    d.ellipse([x-19*s, y-50*s, x+19*s, y-10*s], fill=(9, 13, 18, 255))
    d.polygon([(x-21*s, y-43*s), (x+21*s, y-43*s), (x+24*s, y-2*s), (x-23*s, y+3*s)], fill=(9, 13, 18, 255))
    if umbrella:
        d.line([(x+17*s, y-18*s), (x+17*s, y-145*s)], fill=(25, 34, 43, 255), width=max(2, int(4*s)))
        d.pieslice([x-100*s, y-225*s, x+130*s, y-95*s], 180, 360,
                   fill=(17, 28, 39, 240), outline=(95, 135, 160, 170), width=max(1, int(2*s)))


def grandmother(d, x, y, s=1.0):
    d.ellipse([x-22*s, y-55*s, x+22*s, y-10*s], fill=(45, 32, 27, 255))
    d.polygon([(x-36*s, y-8*s), (x+36*s, y-8*s), (x+44*s, y+105*s), (x-44*s, y+105*s)], fill=(42, 55, 67, 255))
    d.rectangle([x-30*s, y+30*s, x+30*s, y+105*s], fill=(116, 83, 54, 220))


def base_scene(shot):
    img = gradient()
    d = ImageDraw.Draw(img, "RGBA")
    # wet street and perspective walls
    d.polygon([(0, 760), (W, 760), (W, H), (0, H)], fill=(8, 17, 25, 255))
    for i in range(7):
        x = 40 + i * 100
        d.polygon([(x, 790), (x+34, 790), (x+120, 1220), (x-80, 1220)], fill=(20, 60, 80, 38))
    d.line([(0, 410), (245, 640), (245, 900)], fill=(55, 78, 92, 90), width=3)
    d.line([(W, 390), (480, 640), (480, 900)], fill=(55, 78, 92, 90), width=3)
    return img, d


def draw_shot(shot):
    n, scene = shot["index"], shot["scene"]
    img, d = base_scene(shot)

    if scene == "street":
        glow(img, (120, 330), 210, (0, 190, 230), 110)
        d = ImageDraw.Draw(img, "RGBA")
        # Chinese arch / gate silhouette
        d.rectangle([70, 280, 650, 330], fill=(25, 20, 22, 255))
        d.polygon([(40, 280), (360, 205), (680, 280)], fill=(34, 24, 26, 255))
        for x in (110, 610):
            d.rectangle([x, 320, x+34, 760], fill=(24, 22, 25, 255))
        d.text((245, 345), "เยาวราช", font=fnt(44), fill=(130, 235, 245, 235))
        man(d, 370, 650, 1.18, True)

    elif scene == "puddle":
        d.ellipse([70, 690, 650, 1080], fill=(10, 24, 36, 255), outline=(60, 100, 120, 130), width=3)
        for r in (45, 90, 140):
            d.arc([360-r, 860-r//3, 360+r, 860+r//3], 0, 360, fill=(100, 150, 170, 110), width=2)
        glow(img, (360, 855), 130, (255, 190, 85), 200)
        d = ImageDraw.Draw(img, "RGBA")
        # boots
        d.rounded_rectangle([220, 500, 320, 730], radius=28, fill=(7, 10, 15, 255))
        d.rounded_rectangle([390, 500, 490, 730], radius=28, fill=(7, 10, 15, 255))
        # key shape in water
        d.ellipse([315, 800, 355, 840], outline=(255, 215, 130, 255), width=6)
        d.line([(350, 832), (420, 885)], fill=(255, 205, 110, 255), width=8)

    elif scene == "key":
        glow(img, (360, 710), 280, (255, 180, 70), 160)
        d = ImageDraw.Draw(img, "RGBA")
        d.ellipse([145, 650, 575, 940], fill=(30, 25, 24, 255))
        for i in range(4):
            d.rounded_rectangle([300+i*52, 595-i*7, 340+i*52, 760], radius=18, fill=(34, 28, 27, 255))
        d.ellipse([300, 675, 345, 720], outline=(255, 215, 130, 255), width=7)
        d.line([(338, 710), (420, 770)], fill=(255, 200, 100, 255), width=9)
        d.ellipse([230, 205, 500, 540], fill=(13, 17, 24, 235))
        d.text((250, 250), "ความทรงจำ", font=fnt(34), fill=(210, 225, 235, 150))

    elif scene == "memory":
        glow(img, (370, 650), 300, (255, 175, 80), 130)
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([110, 330, 610, 930], radius=28, fill=(55, 38, 30, 170), outline=(255, 205, 130, 120), width=3)
        grandmother(d, 360, 570, 1.35)
        # table and bowls
        d.rectangle([170, 850, 550, 890], fill=(92, 62, 38, 230))
        for x in (245, 390):
            d.ellipse([x, 815, x+90, 855], fill=(235, 220, 195, 230))
        man(d, 130, 760, 0.75, False)

    elif scene in ("shop", "home"):
        glow(img, (520, 650), 280, (255, 180, 75), 180)
        d = ImageDraw.Draw(img, "RGBA")
        d.rounded_rectangle([410, 350, 655, 940], radius=10, fill=(61, 40, 25, 255), outline=(120, 82, 48, 255), width=6)
        d.polygon([(620, 370), (655, 350), (655, 940), (620, 920)], fill=(255, 205, 120, 220))
        d.rectangle([430, 300, 640, 365], fill=(35, 24, 20, 255))
        d.text((442, 312), "ร้านขนมหวาน", font=fnt(27), fill=(255, 220, 160, 245))
        d.ellipse([455, 650, 475, 670], fill=(230, 180, 95, 255))
        man(d, 205, 650, 1.05, False)
        if scene == "home":
            grandmother(d, 535, 590, 0.8)
            d.ellipse([470, 835, 570, 875], fill=(240, 225, 200, 240))
            d.text((105, 990), "กลับบ้าน", font=fnt(38), fill=(255, 225, 180, 210))

    rain(img, 100 + n * 13)
    d = ImageDraw.Draw(img, "RGBA")
    d.text((38, 42), f"BANGKOK / {n:02d}", font=fnt(25), fill=(175, 220, 235, 210))
    d.text((38, 82), shot["scene"].upper(), font=fnt(21), fill=(150, 180, 195, 170))
    # bottom scrim for subtitles
    for y in range(980, 1280):
        alpha = int(150 * (y - 980) / 300)
        d.line([(0, y), (W, y)], fill=(3, 7, 12, alpha))
    return img.convert("RGB")


def read_wav(path: Path, target_sr=SR):
    with wave.open(str(path), "rb") as w:
        rate = w.getframerate()
        channels = w.getnchannels()
        raw = w.readframes(w.getnframes())
    x = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if channels > 1:
        x = x.reshape(-1, channels).mean(axis=1)
    if rate != target_sr:
        idx = np.linspace(0, len(x) - 1, int(len(x) * target_sr / rate))
        x = np.interp(idx, np.arange(len(x)), x)
    return x


def write_wav(path: Path, x: np.ndarray, sr=SR):
    x = np.clip(x, -0.98, 0.98)
    pcm = (x * 32767).astype(np.int16)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(sr)
        w.writeframes(pcm.tobytes())


def synth_music(duration=30.0):
    n = int(duration * SR)
    t = np.arange(n) / SR
    mix = np.zeros(n)
    chords = [
        (220.0, 261.63, 329.63, 110.0),
        (174.61, 220.0, 261.63, 87.31),
        (261.63, 329.63, 392.0, 130.81),
        (196.0, 246.94, 293.66, 98.0),
        (220.0, 261.63, 329.63, 110.0),
        (261.63, 329.63, 392.0, 130.81),
    ]
    seg = 5.0
    for ci, (f1, f2, f3, root) in enumerate(chords):
        st = ci * seg
        nn = int(6.0 * SR)
        tt = np.arange(nn) / SR
        pad = (np.sin(2*np.pi*f1*tt) + np.sin(2*np.pi*f2*tt) + 0.6*np.sin(2*np.pi*f3*tt)) / 2.6
        env = np.minimum(tt / 0.7, 1.0) * np.minimum((6.0 - tt) / 1.0, 1.0)
        pad *= np.clip(env, 0, 1) * 0.11
        a = int(st * SR)
        b = min(n, a + nn)
        mix[a:b] += pad[:b-a]
        for k in range(10):
            f = (f1 if k % 2 == 0 else f2) * 2
            ln = int(0.8 * SR)
            lt = np.arange(ln) / SR
            pluck = (np.sin(2*np.pi*f*lt) + 0.25*np.sin(2*np.pi*f*2*lt)) * np.exp(-3.0*lt) * 0.07
            p = a + int(k * 0.5 * SR)
            q = min(n, p + ln)
            if p < n:
                mix[p:q] += pluck[:q-p]
        bass_t = np.arange(int(0.7*SR)) / SR
        bass = np.sin(2*np.pi*root*bass_t) * np.exp(-2.2*bass_t) * 0.11
        p = a
        q = min(n, p + len(bass))
        mix[p:q] += bass[:q-p]
    # warm lead in the last 10 seconds
    notes = [329.63, 392.0, 440.0, 523.25]
    for i, f in enumerate(notes):
        st = 20.0 + i * 2.5
        ln = int(2.2 * SR)
        lt = np.arange(ln) / SR
        lead = (np.sin(2*np.pi*f*lt) + 0.2*np.sin(2*np.pi*f*2*lt)) * np.exp(-1.4*lt)
        lead *= np.minimum(lt/0.08, 1) * 0.075
        a = int(st * SR)
        b = min(n, a + ln)
        mix[a:b] += lead[:b-a]
    rnd = np.random.default_rng(2026)
    rain = rnd.standard_normal(n)
    kernel = np.ones(14) / 14
    rain = np.convolve(rain, kernel, mode="same")
    rain /= max(1e-9, np.max(np.abs(rain)))
    mix += rain * 0.018
    fade = int(1.2 * SR)
    mix[:fade] *= np.linspace(0, 1, fade)
    mix[-fade:] *= np.linspace(1, 0, fade)
    return mix


def srt_time(sec):
    ms = int(round(sec * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def run(cmd, cwd=None):
    p = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError(f"command failed: {' '.join(map(str, cmd))}\n{p.stderr[-5000:]}")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--skip-tts", action="store_true")
    args = ap.parse_args()

    data = json.loads((PROJECT / "project.json").read_text(encoding="utf-8"))
    BUILD.mkdir(parents=True, exist_ok=True)
    voice_dir = BUILD / "voice"
    voice_dir.mkdir(exist_ok=True)
    shots = data["shots"]

    # SRT + bilingual cue sheet
    srt = []
    for s in shots:
        srt.append(f"{s['index']}\n{srt_time(s['start'])} --> {srt_time(s['end'])}\n{s['th']}\n")
    (BUILD / "subtitles-th.srt").write_text("\n".join(srt), encoding="utf-8")
    (BUILD / "metadata.json").write_text(json.dumps(data["metadata"], ensure_ascii=False, indent=2), encoding="utf-8")

    # Thai voiceover
    from studio.adapters.voice_studio import speak
    voice_report = []
    for s in shots:
        out = voice_dir / f"shot-{s['index']:02d}.wav"
        if not out.exists() and not args.skip_tts:
            speak(s["th"], data["voice_profile"], out, language="th", duration=4.55)
        if out.exists():
            x = read_wav(out)
            voice_report.append({"shot": s["index"], "seconds": round(len(x)/SR, 2), "file": out.name})
        else:
            voice_report.append({"shot": s["index"], "missing": True})

    # Storyboard plates
    for s in shots:
        p = BUILD / f"shot-{s['index']:02d}.png"
        if not p.exists():
            draw_shot(s).save(p, optimize=True)

    # Music + voice mix
    duration = float(data["duration"])
    mix = synth_music(duration)
    music = mix.copy()
    mix *= 1.0
    # lower music under narration; music synthesis already has a low level
    for s in shots:
        vp = voice_dir / f"shot-{s['index']:02d}.wav"
        if not vp.exists():
            continue
        x = read_wav(vp)
        start = int((s["start"] + 0.22) * SR)
        end = min(len(mix), start + len(x))
        mix[start:end] += x[:end-start] * 1.05
    # gentle limiting / normalization
    peak = float(np.max(np.abs(mix)))
    if peak > 0.96:
        mix = mix / peak * 0.96
    write_wav(BUILD / "mix.wav", mix)

    # Video segments
    clips = []
    for s in shots:
        idx = s["index"]
        clip = BUILD / f"clip-{idx:02d}.mp4"
        if not clip.exists():
            run([str(FFMPEG), "-y", "-loop", "1", "-i", f"shot-{idx:02d}.png",
                 "-t", "5", "-r", "30", "-vf", "scale=1080:1920,format=yuv420p",
                 "-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-an", str(clip)], cwd=BUILD)
        clips.append(clip)
    concat = BUILD / "concat.txt"
    concat.write_text("\n".join(f"file '{p.name}'" for p in clips), encoding="utf-8")
    silent = BUILD / "silent.mp4"
    run([str(FFMPEG), "-y", "-f", "concat", "-safe", "0", "-i", "concat.txt", "-c", "copy", "silent.mp4"], cwd=BUILD)

    style = "FontName=Leelawadee UI,FontSize=18,PrimaryColour=&H00FFFFFF,OutlineColour=&HA0000000,BorderStyle=1,Outline=2,Shadow=0,Alignment=2,MarginV=42"
    final = BUILD / "bangkok-door-v1.mp4"
    run([str(FFMPEG), "-y", "-i", "silent.mp4", "-i", "mix.wav",
         "-vf", f"subtitles=subtitles-th.srt:force_style='{style}'",
         "-map", "0:v:0", "-map", "1:a:0", "-c:v", "libx264", "-preset", "medium", "-crf", "20",
         "-c:a", "aac", "-b:a", "192k", "-t", "30", "-movflags", "+faststart", final.name], cwd=BUILD)

    # Decode verification
    check = subprocess.run([str(FFMPEG), "-v", "error", "-i", final.name, "-f", "null", "-"],
                           cwd=BUILD, capture_output=True, text=True, encoding="utf-8", errors="replace")
    info = subprocess.run([str(FFMPEG), "-i", final.name], cwd=BUILD, capture_output=True,
                          text=True, encoding="utf-8", errors="replace")
    text = info.stderr
    duration_line = next((line.strip() for line in text.splitlines() if "Duration:" in line), "")
    video_line = next((line.strip() for line in text.splitlines() if "Video:" in line), "")
    audio_line = next((line.strip() for line in text.splitlines() if "Audio:" in line), "")

    qa = {
        "version": "v1",
        "file": final.name,
        "bytes": final.stat().st_size,
        "sha256": hashlib.sha256(final.read_bytes()).hexdigest(),
        "duration": duration_line,
        "video": video_line,
        "audio": audio_line,
        "decode_errors": check.stderr.strip(),
        "voice": voice_report,
        "checks": {
            "six_shots": len(shots) == 6,
            "thai_srt": all(any("\u0e00" <= ch <= "\u0e7f" for ch in s["th"]) for s in shots),
            "duration_30s": "00:00:30" in duration_line,
            "vertical_1080x1920": "1080x1920" in video_line,
            "aac_audio": "aac" in audio_line.lower(),
            "decode_clean": check.returncode == 0 and not check.stderr.strip(),
        },
    }
    (BUILD / "qa-v1.json").write_text(json.dumps(qa, ensure_ascii=False, indent=2), encoding="utf-8")

    # Compact GIF preview
    gif = BUILD / "preview.gif"
    if not gif.exists():
        filt = "fps=6,scale=360:640:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=96[p];[s1][p]paletteuse=dither=bayer"
        run([str(FFMPEG), "-y", "-i", final.name, "-vf", filt, "-loop", "0", gif.name], cwd=BUILD)

    print(json.dumps({"final": str(final), "gif": str(gif), "qa": qa["checks"], "bytes": final.stat().st_size}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
