from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

# Door Behind: timed Chinese -> Thai localization. Thai lines are short enough
# for vertical subtitles; timing follows the 15-second animatic.
SEGMENTS = [
    {
        "index": 1, "start": 0.0, "end": 3.5,
        "zh": "凌晨 0:17，我走进一条没有名字的巷子。",
        "th": "ตอน 00:17 น. ฉันเดินเข้าไปในซอยที่ไม่มีชื่อ",
    },
    {
        "index": 2, "start": 3.5, "end": 7.0,
        "zh": "脚下，有什么东西在发光。",
        "th": "ใต้เท้า มีบางอย่างกำลังเรืองแสง",
    },
    {
        "index": 3, "start": 7.0, "end": 10.5,
        "zh": "一把钥匙，像等了我很久。",
        "th": "กุญแจดอกหนึ่ง ราวกับรอฉันมานาน",
    },
    {
        "index": 4, "start": 10.5, "end": 15.0,
        "zh": "可我身后，什么时候多了一扇门？",
        "th": "แต่ข้างหลังฉัน มีประตูบานนี้ตั้งแต่เมื่อไหร่?",
    },
]

METADATA = {
    "title_zh": "门在身后",
    "title_th": "ประตูที่อยู่ข้างหลังฉัน",
    "logline_th": "หญิงสาวคนหนึ่งเก็บกุญแจเรืองแสงในซอยยามค่ำคืน และพบว่าข้างหลังเธอมีประตูที่ไม่เคยเห็นมาก่อน",
    "caption_th": "เมื่อกุญแจดอกหนึ่งพาเธอไปสู่ประตูที่ไม่มีอยู่ในความทรงจำ #หนังสั้น #AIvideo #ระทึกขวัญ",
    "hashtags": ["#หนังสั้น", "#AIvideo", "#AIภาพยนตร์", "#ระทึกขวัญ", "#เรื่องเล่า", "#fyp"],
    "bangkok_variant": {
        "location": "ซอยแห่งหนึ่งในเยาวราช กรุงเทพฯ",
        "note": "Use Yaowarat/Charoen Krung neon and rainy-night alley texture as optional establishing shots; keep the story universal.",
        "hashtags": ["#กรุงเทพฯ", "#เยาวราช", "#Bangkok", "#Thailand"],
    },
    "platform_notes": {
        "aspect": "9:16",
        "hook": "First 3 seconds: rain, alley and the first subtitle line; reveal the glowing key before 7s.",
        "subtitle": "Two lines max, safe area above TikTok/Reels UI; verify Thai tone marks on device.",
        "languages": ["th", "zh-CN", "en"],
    },
}


def srt_time(seconds: float) -> str:
    ms = int(round(seconds * 1000))
    h, ms = divmod(ms, 3_600_000)
    m, ms = divmod(ms, 60_000)
    s, ms = divmod(ms, 1000)
    return f"{h:02d}:{m:02d}:{s:02d},{ms:03d}"


def write_outputs(segments: list[dict], out: Path) -> None:
    out.mkdir(parents=True, exist_ok=True)
    srt = []
    for seg in segments:
        srt.append(
            f"{seg['index']}\n{srt_time(seg['start'])} --> {srt_time(seg['end'])}\n{seg['th']}\n"
        )
    (out / "subtitles-th.srt").write_text("\n".join(srt), encoding="utf-8")

    voice = [
        {"index": s["index"], "start": s["start"], "end": s["end"], "text": s["th"],
         "language": "th", "voice": "JJLin-Alpha", "targetDurationSec": round(s["end"] - s["start"], 2)}
        for s in segments
    ]
    (out / "voiceover-th.json").write_text(json.dumps(voice, ensure_ascii=False, indent=2), encoding="utf-8")
    (out / "metadata-th.json").write_text(json.dumps(METADATA, ensure_ascii=False, indent=2), encoding="utf-8")

    with (out / "bilingual.csv").open("w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["index", "start", "end", "zh", "th"])
        for s in segments:
            writer.writerow([s["index"], s["start"], s["end"], s["zh"], s["th"]])

    print(f"written {len(segments)} segments to {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description="Create Thai SRT, voiceover cues and platform metadata")
    ap.add_argument("--input", help="optional JSON list with index/start/end/zh/th")
    ap.add_argument("--out", default="localization/examples/door-behind-th")
    args = ap.parse_args()
    segments = json.loads(Path(args.input).read_text(encoding="utf-8")) if args.input else SEGMENTS
    write_outputs(segments, Path(args.out))


if __name__ == "__main__":
    main()
