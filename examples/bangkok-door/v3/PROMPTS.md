# v3 视频节点四组提示词

## 1. 资产绑定

每个镜头必须声明角色、场景、道具与音频。参考名称与 AI Editor 一致：

- 角色：`阿明 / Ming`（`ref-agent-1796306870334-a93d04`）、`外婆 / Grandma`
- 场景：`Yaowarat Rain Alley`、`Grandma Dessert Shop`
- 道具：`Brass Key`、`Old Acoustic Guitar`
- 音频：A=`part-A.wav`（0–8.5s）、B=`part-B.wav`（8.5–18.5s）、C=`part-C.wav`（18.5–30s）

通用绑定模板：

```text
Use only the locked character face, hair, mole and costume from the reference.
Keep the alley layout, neon direction, shop door, key material and guitar scratches consistent.
Do not swap identities, add people, change the era or alter the props.
Audio cue: PART_ID; align actions and lip-sync to the supplied Thai vocal timeline.
```

## 2. 表演、姿态与演奏

```text
Ming: restrained and natural, shoulders slightly guarded at first. Right hand holds the brass key.
Eye lines: look down at the key in shot 3, then look back over his right shoulder toward the shop.
In shots 5–6 he sits with the acoustic guitar: left hand forms slow chords, right hand strums 4/4,
fingers contact the strings accurately, breathing visible, no exaggerated crying.
For singing: Thai lip-sync follows the vocal phrase exactly; mouth shapes stay natural,
jaw and throat move with breathing; expression becomes warmer on the final chorus.
Grandma: soft background movement, faint smile, no lip-sync required.
```

## 3. 时间线、歌词与运镜

| 段落 | 时间 | 镜头 | 歌词/旁白 | 运镜 |
|---|---|---|---|---|
| A | 0–4.5 | 1 | 泰语旁白 1 | 低机位缓慢推进 |
| A | 4.5–8.5 | 2 | 无对白，雨声/水滴 | 俯拍轻微下摇 |
| B | 8.5–13.5 | 3 | 泰语旁白 3 | 钥匙与眼睛缓慢推近 |
| B | 13.5–18.5 | 4 | 无对白，外婆回忆 | 柔焦叠化、轻微手持 |
| C | 18.5–24 | 5 | `ประตูข้างหลัง แสงในฝ่ามือ` | 中景固定，轻微推近 |
| C | 24–30 | 6 | `ลมคืนนี้ พาความทรงจำกลับมา` / `ทุกช่องแสง มีบ้านที่รอเราอยู่` | 缓慢拉远，停在门口 |

每段先生成 2–3 个镜头，检查动作与口型，再进入下一段；A/B/C 全部通过后合并。

## 4. 画面质感与风格

```text
Premium Thai family mystery drama, 35mm anamorphic film still, natural skin texture,
teal-blue rain shadows and warm amber tungsten practicals, wet asphalt reflections,
volumetric rain and soft haze, shallow depth of field, subtle film grain, restrained contrast,
no oversaturated neon, no horror makeup, no fantasy overload.
9:16 vertical composition, faces and guitar hands kept inside the central safe area.
```

## 负面约束

```text
avoid face swap, identity drift, extra fingers, broken guitar strings, incorrect hand placement,
floating key, modern fantasy costumes, readable gibberish text, watermark, logo,
exaggerated lip movement, teeth artifacts, sudden camera jumps, extra characters.
```
