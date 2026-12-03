# 阿明选角与资产锁定

## 角色锁定卡

- 25 岁泰华青年，曼谷城市气质，清瘦、短黑发、深棕眼睛、自然橄榄肤色。
- 深海军蓝亚麻衬衫、细银链、黑长裤；右手握黄铜钥匙。
- 右眼下有一颗小痣，作为跨镜头一致性标记。
- 表演：克制、观察力强，悲伤不外露；弹吉他时肩膀逐渐放松。
- 声音：低沉温暖的曼谷泰语男声（当前 VoiceStudio `d20a0d6f`）。

## 多模型测试

同一选角提示词、同一构图要求，分别测试：

| 模型 ID | 说明 | 当前状态 |
|---|---|---|
| `nano-banana-21-fal` | Nano Banana 2.1 | 等待 FAL key |
| `seedream-v5-pro-fal` | Seedream 5.0 Pro | 等待 FAL key |
| `gpt-image-2-fal-t2i` | GPT Image 2 文生图（对应“Image 2.5”的可用型号） | 等待 FAL key |

在 AI Editor 的 Settings → AI providers 配置 FAL key 后运行：

```bash
python examples/bangkok-door/v3/run_model_matrix.py
```

每个模型输出保存到 `model-tests/`。若某个模型返回额度/权限错误，记录后继续下一个。

## 面部选择标准

1. 年龄与泰华特征吻合，避免过度欧美化或网红脸。
2. 正面光下五官清晰，皮肤真实，不过度磨皮。
3. 右眼下小痣、眉形、发型和脸型可在后续角度中保持。
4. 中性表情与轻微情绪都成立，适合特写和弹唱镜头。
5. 先选一张主参考，再生成正面/侧面/背面；三视图通过后才允许批量出视频。

选定后把最佳图片路径写入：

```bash
python -m studio.adapters.ai_editor_client call project_upsert_reference \
  --args '{"id":"ref-agent-1796306870334-a93d04","imagePath":"PATH_TO_FACE.jpg"}'
```

## 三视图提示词

```text
Character turnaround sheet of the same Thai-Chinese man, 25 years old, short black hair,
warm brown eyes, small mole below the right eye, lean face, dark navy linen shirt and silver chain.
Three full-body views: front, exact side profile, back; neutral standing pose, same scale,
same costume and lighting, clean warm-grey studio background, cinematic realism,
natural skin texture, high detail, no text, no watermark, no extra characters.
```

## 人物 + 场景合图提示词

```text
Cinematic production reference image: Ming, the locked Thai-Chinese character, standing in
Yaowarat Rain Alley at night, transparent umbrella, dark navy linen shirt, brass key in his right hand.
Behind him the Chinese gate and teal neon reflections; on the right, the warm doorway of
Grandma Dessert Shop with dark wood and coconut desserts. Rain, wet stone, teal and amber palette,
35mm anamorphic film still, shallow depth of field, 9:16, no text, no watermark.
```

## 资产板提示词（可选）

```text
One horizontal production board with three sections: character turnaround of Ming,
two environment concepts (Yaowarat alley and Grandma Dessert Shop), and close-ups of the brass key
and old acoustic guitar. Consistent cinematic realism, labels left blank, clean dark layout,
no readable text, no watermark.
```
