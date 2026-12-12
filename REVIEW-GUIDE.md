# LibTV 复刻与本地制作台 · 验收入口

## 在线审查

- Beymo 主页：<https://changs0899-stack.github.io/beymo-creator-skills/beymo/>
- Framecraft Studio：<https://changs0899-stack.github.io/beymo-creator-skills/studio/>
- 根入口：<https://changs0899-stack.github.io/beymo-creator-skills/>
- LibTV 复刻仅保留在仓库 `replica/libtv-replica/` 供本地参考，不再发布为公开网站；本地查看方法见下方“本地启动”。

线上为静态版本，使用公开内容快照和浏览器本地存储；任务 worker、SQLite、FFmpeg、AI Editor 文件桥接需要本地服务。

## 本地启动

```bash
python -m pip install -r requirements.txt
python -m server.app
```

默认地址为 `http://127.0.0.1:8787`：

- Beymo：`http://127.0.0.1:8787/beymo/`
- Studio：`http://127.0.0.1:8787/libtv-studio/`
- LibTV 参考复刻：`http://127.0.0.1:8787/`

FFmpeg 不在 PATH 时设置 `FFMPEG_PATH` 为本机 ffmpeg 可执行文件；渲染还需要 ffprobe 的完整验收脚本可在 CI 环境运行。

## 建议检查路径

1. **公开内容**：活动搜索/状态筛选/整卡进入；学院全文搜索、分步跟练；精选分类、简介搜索、作者页和相关作品。
2. **项目**：新建、搜索、复制、版本恢复、统一 JSON 与 AI Editor 导入导出。
3. **导演台**：镜头复制、时长、入点、变速、转场、调色、Ken Burns、3D 机位、审阅和 SRT/EDL/CSV 导出。
4. **音频与渲染**：旁白/BGM 地址、音量和淡化；字幕样式；真实 FFmpeg 渲染、版本切换和交付检查。
5. **资产与任务**：素材搜索、标签、批量附加/删除；任务筛选、失败重试、产物入库和通知中心。
6. **桌面与插件**：官方安装包下载；本地媒体目录授权读取；AI Editor 连接检测。
7. **响应式与快捷键**：390px、768px、1024px、1280px；`/` 打开技能，`Ctrl/Cmd+K` 命令面板。

## 已验证

- 59 项后端/worker 测试。
- 最新本地真实浏览器 UI E2E：13/13 步通过，包含 SRT/EDL/CSV、渲染回写、成片播放、ZIP 发布包、指标导入和 390px 弹窗。
- Beymo 视频实测可播放；本地 `/beymo/`、`/libtv-studio/` 目录索引可访问。
- 524 条公开 Feed、20 份活动规则、15 篇学院文章、16 个技能、3 个桌面安装包。
- 真实图片调色/转场/字幕渲染和双轨音频淡化混音。
- 线上 Pages 冒烟、390px 弹窗与多档平板/桌面宽度检查。

## 未伪装成已完成

- LibTV OAuth、云项目、官方技能市场、支付、发票和订单履约。
- 付费图像/视频 Provider 余额与真实生成；未返回生成结果时保持 `pending_provider`。
- 内容审核 Provider、平台自动发布和数据 OAuth。
- 官方 `/mobile` 公开页当前为 404，因此未生成虚构二维码。
- AI Editor 实时 MCP 概览接口曾在 120 秒后超时；当前可用的是文件级双向同步。
- 尚未声称像素级 1:1、完整多轨时间线、关键帧系统或长文母语审校完成。
