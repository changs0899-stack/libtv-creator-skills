---
name: thai-music-localization
description: 将中文短视频与歌曲本地化为泰语并适配泰国 YouTube Shorts、TikTok、Instagram Reels，包含字幕、配音、曼谷文化改写、中文歌转泰语演唱、Seed-VC/JJLin 音色转换、混音与验收。用户提到泰国市场、泰语翻译、中文歌转泰语、泰语配音、JJLin 声库或东南亚短视频时使用。
---

# 泰国短视频与歌曲本地化

## 输入

中文脚本/歌词、视频或歌曲、目标时长、泰国平台、是否使用 JJLin 音色、是否做曼谷地域版本。缺省：9:16、泰语字幕 + 泰语旁白、YouTube Shorts / TikTok / Reels、前 3 秒钩子。

## 视频本地化

1. 先翻译意思，再按镜头时长压缩；每句字幕最多两行，避免泰语声调符号被 UI 遮挡。
2. 使用自然泰语口语：巷子用 `ซอย`，时间用 `00:17 น.`；旁白人称保持一致。
3. 文化适配只服务故事：曼谷版本可加入 Yaowarat / Charoen Krung 的雨夜霓虹、街边摊贩、tuk-tuk 等环境镜头；避免把无关的王室、宗教符号放进恐怖或搞笑桥段。
4. 输出 `subtitles-th.srt`、逐段 `voiceover-th.json`、中泰对照 CSV、标题/简介/标签。
5. 用 VoiceStudio 逐段生成旁白，`language=th`，记录实际时长；与镜头差超过 0.4 秒时调整 speed 或剪辑点。
6. 混音时旁白优先，BGM 约 -18～-22 dB；检查泰语咬字、声调、爆音和字幕安全区。

## 中文歌转泰语歌

1. 分轨：人声、伴奏、和声；保留原曲速度、调式和段落时间轴。
2. 译配而不是直译：逐句对齐旋律音节、换气点、重音和韵脚；副歌第一句保留核心记忆点。
3. 生成泰语演唱 guide：泰语歌手、Suno/歌声合成或自行演唱。TTS 可用于歌词节奏参考和旁白，但不直接替代演唱旋律。
4. Seed-VC 转换：source 是干净泰语演唱人声，target 是 JJLin 参考音频，checkpoint 使用 `jj-lin-svc-300.pth`，配置为 44.1kHz SVC yml。默认 `diffusion-steps 30`、`inference-cfg-rate 0.7`、`f0-condition True`，按音域调整 `semi-tone-shift`。
5. 逐首比较 candidate-1/2、CFG、步数和移调；对咬字含混、高音失真、重复段重跑或修音。
6. 与伴奏/和声混音，做响度、齿音、混响和平台编码检查。

## 命令

```bash
# 生成泰语字幕与配音 cue
python -m localization.thai --out localization/examples/door-behind-th

# 泰语旁白（voice 为 VoiceStudio profile id）
python -m studio.adapters.voice_studio speak --text "..." --voice d20a0d6f --language th --out out.wav

# Seed-VC：先打印命令，确认 Seed-VC 仓库后加 --run
python -m studio.adapters.seed_vc --source guide-th.wav --out svc-out --seed-vc PATH_TO_SEED_VC --run
```

## 验收

- 泰语母语者检查自然度、声调与文化表达；
- 每句字幕与配音在镜头内读完；
- 歌曲每句卡在旋律与换气点，副歌记忆点清晰；
- 视频在手机端检查字幕安全区、封面和标题；
- 记录模型、参数、参考音频版本和实际耗时；权重与个人声库保留在私有仓库/本地，不进入公开代码仓库。
