"""V2: cinematic AI plates, slower edit, selective narration and film grading."""
from __future__ import annotations

import importlib.util
import json
import subprocess
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("v1", HERE / "produce_bangkok_sample.py")
v1 = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v1)

PROJECT = v1.PROJECT
BUILD = PROJECT / "build-v2"
FRAMES = BUILD / "selected"
VOICE = PROJECT / "build" / "voice"
FFMPEG = v1.FFMPEG

TIMES = [
    (1, 0.0, 4.5), (2, 4.5, 8.5), (3, 8.5, 13.5),
    (4, 13.5, 18.5), (5, 18.5, 24.0), (6, 24.0, 30.0),
]
NARRATED = {1, 3, 5, 6}


def make_title():
    p = BUILD / "title.png"
    if p.exists():
        return p
    im = Image.new("RGBA", (1080, 1920), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    font_th = ImageFont.truetype(r"C:\Windows\Fonts\LeelawUI.ttf", 66)
    font_small = ImageFont.truetype(r"C:\Windows\Fonts\LeelawUI.ttf", 25)
    font_en = ImageFont.truetype(r"C:\Windows\Fonts\Tahoma.ttf", 22)
    d.text((72, 245), "B A N G K O K   /   0 0 : 1 7", font=font_small, fill=(190, 226, 235, 210))
    d.line([(74, 305), (210, 305)], fill=(218, 174, 105, 230), width=3)
    d.text((70, 330), "ประตูข้างหลัง", font=font_th, fill=(245, 241, 232, 245))
    d.text((74, 425), "T H E   D O O R   B E H I N D", font=font_en, fill=(218, 174, 105, 220))
    im.save(p)
    return p


def make_srt(data):
    by_index = {s["index"]: s for s in data["shots"]}
    lines = []
    for idx, start, end in TIMES:
        s = by_index[idx]
        lines.append(f"{idx}\n{v1.srt_time(start)} --> {v1.srt_time(end)}\n{s['th']}\n")
    (BUILD / "subtitles-th.srt").write_text("\n".join(lines), encoding="utf-8")


def mix_audio():
    sr = v1.SR
    mix = v1.synth_music(30.0) * 0.92
    # sparse low-frequency transitions at cuts
    rnd = np.random.default_rng(99)
    for _, start, _ in TIMES[1:]:
        n = int(0.55 * sr)
        tt = np.arange(n) / sr
        noise = rnd.standard_normal(n)
        kernel = np.ones(24) / 24
        sweep = np.convolve(noise, kernel, mode="same") * np.exp(-4.5 * tt) * 0.12
        a = int(start * sr)
        b = min(len(mix), a + n)
        mix[a:b] += sweep[:b-a]
    for idx, start, end in TIMES:
        if idx not in NARRATED:
            continue
        vp = VOICE / f"shot-{idx:02d}.wav"
        if not vp.exists():
            continue
        x = v1.read_wav(vp)
        a = int((start + 0.22) * sr)
        b = min(len(mix), a + len(x))
        mix[a:b] += x[:b-a] * 1.02
    fade = int(1.4 * sr)
    mix[-fade:] *= np.linspace(1, 0, fade)
    peak = float(np.max(np.abs(mix)))
    if peak > 0.96:
        mix = mix / peak * 0.96
    v1.write_wav(BUILD / "mix-v2.wav", mix)


def render_clips():
    clips = []
    for idx, start, end in TIMES:
        duration = end - start
        source = FRAMES / f"shot-{idx:02d}.jpg"
        if not source.exists():
            raise FileNotFoundError(f"missing AI frame {source}")
        clip = BUILD / f"clip-{idx:02d}.mp4"
        frames = int(duration * 30)
        vf = (
            "scale=1440:2560,"
            f"zoompan=z='min(zoom+0.00032,1.05)':d=1:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':"
            f"s=1080x1920:fps=30,"
            "eq=contrast=1.09:saturation=0.88:brightness=-0.018,"
            "colorbalance=bs=0.045:rs=-0.025:gs=0.012,"
            "vignette=angle=PI/5,noise=alls=3:allf=t,format=yuv420p"
        )
        if not clip.exists():
            v1.run([str(FFMPEG), "-y", "-loop", "1", "-i", str(source), "-t", str(duration),
                    "-r", "30", "-vf", vf, "-c:v", "libx264", "-preset", "veryfast",
                    "-crf", "18", "-an", str(clip)])
        clips.append(clip)
    concat = BUILD / "concat-v2.txt"
    concat.write_text("\n".join(f"file '{p.name}'" for p in clips), encoding="utf-8")
    silent = BUILD / "silent-v2.mp4"
    v1.run([str(FFMPEG), "-y", "-f", "concat", "-safe", "0", "-i", concat.name,
            "-c", "copy", silent.name], cwd=BUILD)
    return silent


def final_render(title):
    style = ("FontName=Leelawadee UI,FontSize=15,PrimaryColour=&H00F4F1EA,"
             "OutlineColour=&H70000000,BorderStyle=1,Outline=1,Shadow=0,"
             "Alignment=2,MarginV=52")
    filt = (
        "[2:v]format=rgba,fade=in:st=0.35:d=0.55:alpha=1,"
        "fade=out:st=2.9:d=0.65:alpha=1[title];"
        "[0:v][title]overlay=0:0[vt];"
        f"[vt]subtitles=subtitles-th.srt:force_style='{style}'[v]"
    )
    out = "bangkok-door-v2.mp4"
    v1.run([
        str(FFMPEG), "-y", "-i", "silent-v2.mp4", "-i", "mix-v2.wav",
        "-loop", "1", "-t", "4", "-i", title.name,
        "-filter_complex", filt, "-map", "[v]", "-map", "1:a:0",
        "-c:v", "libx264", "-preset", "medium", "-crf", "19",
        "-c:a", "aac", "-b:a", "192k", "-t", "30", "-movflags", "+faststart", out,
    ], cwd=BUILD)
    return BUILD / out


def qa(final):
    check = subprocess.run([str(FFMPEG), "-v", "error", "-i", final.name, "-f", "null", "-"],
                           cwd=BUILD, capture_output=True, text=True, encoding="utf-8", errors="replace")
    info = subprocess.run([str(FFMPEG), "-i", final.name], cwd=BUILD, capture_output=True,
                          text=True, encoding="utf-8", errors="replace").stderr
    lines = [line.strip() for line in info.splitlines()]
    result = {
        "version": "v2",
        "bytes": final.stat().st_size,
        "duration": next((x for x in lines if "Duration:" in x), ""),
        "video": next((x for x in lines if "Video:" in x), ""),
        "audio": next((x for x in lines if "Audio:" in x), ""),
        "decode_errors": check.stderr.strip(),
        "narrated_shots": sorted(NARRATED),
    }
    result["checks"] = {
        "duration_30s": "00:00:30" in result["duration"],
        "vertical_1080x1920": "1080x1920" in result["video"],
        "aac": "aac" in result["audio"].lower(),
        "decode_clean": check.returncode == 0 and not check.stderr.strip(),
        "six_ai_frames": all((FRAMES / f"shot-{i:02d}.jpg").exists() for i in range(1, 7)),
    }
    (BUILD / "qa-v2.json").write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


def previews(final):
    gif = BUILD / "preview-v2.gif"
    filt = "fps=6,scale=360:640:flags=lanczos,split[s0][s1];[s0]palettegen=max_colors=110[p];[s1][p]paletteuse=dither=bayer"
    if not gif.exists():
        v1.run([str(FFMPEG), "-y", "-i", final.name, "-vf", filt, "-loop", "0", gif.name], cwd=BUILD)
    # contact sheet from source frames
    thumbs = []
    for i in range(1, 7):
        im = Image.open(FRAMES / f"shot-{i:02d}.jpg").convert("RGB")
        thumbs.append(im.resize((270, 480)))
    sheet = Image.new("RGB", (810, 960), (7, 11, 16))
    d = ImageDraw.Draw(sheet)
    for i, im in enumerate(thumbs):
        x, y = (i % 3) * 270, (i // 3) * 480
        sheet.paste(im, (x, y))
        d.text((x + 10, y + 10), f"{i+1:02d}", fill=(230, 190, 120))
    sheet.save(BUILD / "contact-sheet-v2.jpg", quality=92)
    return gif


def main():
    BUILD.mkdir(parents=True, exist_ok=True)
    data = json.loads((PROJECT / "project.json").read_text(encoding="utf-8"))
    make_srt(data)
    title = make_title()
    mix_audio()
    render_clips()
    final = final_render(title)
    result = qa(final)
    gif = previews(final)
    print(json.dumps({"final": str(final), "gif": str(gif), "qa": result["checks"],
                      "bytes": final.stat().st_size}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
