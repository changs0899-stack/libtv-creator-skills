# 本地运行数据同步

公开代码仓库只保存源码、技能、公开证据和 QA 报告。视频、音频、SQLite、TTS/Seed-VC 与渲染产物同步到私有仓库：

<https://github.com/changs0899-stack/libtv-studio-runtime>

## 同步内容

- `examples/bangkok-door/build*`、`v3` 中的媒体与 QA；
- `server/data/studio.db`、任务音频和渲染 artifact；
- 其他被 `.gitignore` 排除但有交付价值的本地文件；
- `MANIFEST.json` 记录路径、字节数和 SHA-256。

`__pycache__` 和 `*.pyc` 属于可再生成缓存，不同步。

## 后续同步

```bash
python scripts/sync_runtime.py --push
```

默认目标为 `../libtv-studio-runtime`，可用 `LIBTV_RUNTIME_REPO` 指定其他私有检出目录。

## 恢复

将私有仓库中的目录按相对路径复制回 `libtv-creator-skills`，例如：

```bash
cp -R examples /path/to/libtv-creator-skills/
cp -R server/data /path/to/libtv-creator-skills/server/
```

该私有仓库可能包含本地项目路径、声音参考和生成历史，请勿改为公开。
