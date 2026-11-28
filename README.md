# Lily Explainer Workflow

在 Codex 中调用 `$lily-explainer-workflow`，附上文章或链接，即可启动科普视频制作。每期先定创作风格，再做口播、配音、分镜和样片。样片确认后，用同一个 Remotion 工程完成全片。

## 首次使用

工作流会根据本期输入和交付要求检查环境，并提示需要配置的项目。已有的连接和软件可以直接复用。

| 能力 | 配置或软件 | 何时需要 |
| --- | --- | --- |
| 微信文章和配图 | 在 Codex 中连接并授权 TikHub 微信公众号 MCP | 输入是微信公众号链接时 |
| ima 笔记 | 使用可用的 ima 工具或可访问的分享链接 | 输入是 ima 笔记时 |
| 中文口播润色 | 可用的 `human-writing` Skill | 改写口播时 |
| 豆包配音 | 接入 `doubao-voice-clone`，通过环境或安全配置提供 `DOUBAO_API_KEY`，选择本人或有权使用的复刻音色 | 需要豆包合成时。也可直接导入已有音频 |
| 视频制作和渲染 | Node.js、npm、Remotion，以及 Remotion 可用的 Chrome 或 Chromium | 输出样片或成片时 |
| 加速和规格验证 | FFmpeg、ffprobe | 变速导出和检查 MP4 时 |
| AI 素材加工与生成 | 可用的图像编辑或生成工具，例如 ImageGen | 现有素材需要风格转换或补充原创素材时 |

也可以直接提供正文、图片和配音文件，然后从对应阶段继续。API Key 放在安全配置里，与文章、工程和仓库文件分开保存。

## 调用示例

> 用 `$lily-explainer-workflow` 把这篇文章做成科普视频，先给我几种适合这期的 Creative Style。链接见下方。

[查看七阶段工作流](SKILL.md)


## 选风格与素材

每期用 [16 种风格预设](references/style-library.md) 起步，选定后写入 style.md。素材可来自自有库、外部授权库、已有素材的 AI 加工、AI 原创、程序化图形或权威资料。每期的复用与加工约定记在 asset-policy.md。详见 [素材策略](references/asset-strategy.md)。

本仓库的自定义 Skill 入口在 [SKILL.md](SKILL.md)。Creative Style 和 Asset Strategy 随入口提供配置模板，可在同一次调用中使用。human-writing 和 doubao-voice-clone 由各自的安装位置提供。


## 在终端初始化和验证

运行 `python3 scripts/init_episode.py <项目根目录>` 初始化单集。填写 beats.json 并将配音按段落 ID 放入 voice-segments，运行 `python3 scripts/concat_audio.py <单集目录>`。填写分镜后进入单集的 remotion 目录，执行 `npm install` 和 `npm run studio`。导出时执行 `npm run render -- ../exports/final.mp4`，再用 `scripts/qa_verify.sh` 检查规格并抽帧。详见 [数据契约](references/schemas.md)。
