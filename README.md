# Lily Explainer Workflow

在 Codex 里把文章、微信公众号内容或 ima 笔记做成科普视频。你可以从一篇文章开始，也可以带着口播稿、配音或分镜继续做。工作流会交付 MP4、可编辑的 Remotion 工程和素材来源记录。

## 开始制作

已安装的用户可以直接调用：

> 用 `$lily-explainer-workflow` 把下面这篇文章做成科普视频。先给我几种适合这期的创作风格。

首次安装时，把整个仓库目录放进个人 Skills 目录 `~/.agents/skills/lily-explainer-workflow/`。工作流入口和制作所需文件随仓库提供。 [SKILL.md](SKILL.md)

已经有偏好的话，可以一起给出受众、发布平台、画幅、目标时长、配音和可用素材。横版默认 1080p、30 fps，原速口播约 90–120 秒，成片默认以 1.25 倍速导出并保留音高。

## 在本项目中单独调用自定义 Skills

在 Codex 中打开本仓库，从项目内调用以下两个 Skill。仓库已在 `.agents/skills/` 提供入口。

- `$lily-creative-style` 根据文章、主题或参考图比较风格，并编写本期风格说明。 [Creative Style Skill](skills/lily-creative-style/SKILL.md) · [带图风格指南](STYLE-GUIDE.md)
- `$lily-asset-strategy` 根据分镜、风格和可用素材库，为每个镜头规划并登记素材。 [Asset Strategy Skill](skills/lily-asset-strategy/SKILL.md)

需要补充实拍素材时，也可以调用 `$lily-pexels` 搜索照片和视频。有合适的已有素材时可以直接复用。 [lily-pexels](.agents/skills/lily-pexels/SKILL.md)

## 每期怎么走

1. **选题与事实核查。** 确定视频要回答的问题，把关键说法和证据写进单集底稿。
2. **确认事实、风格与口播。** 有指定风格就沿用。需要比较时，用同一个知识点展示 3–4 种开场、画面和声音节奏。将确认结果记入单集 `style.md`。 [创作风格选择指南](STYLE-GUIDE.md)
3. **配音、分镜与样片。** 先将配音调到目标速度，再对齐字幕和动效。按镜头挑选自有或授权素材，也可加工已有素材或按需生成。交付约 30 秒样片供确认。 [素材策略 Skill](skills/lily-asset-strategy/SKILL.md)
4. **确认样片后交付成片。** 用同一工程完成全片，检查音画、字幕和成片规格。返修时从受影响的稿件、音频或镜头继续。

## 首次使用所需工具

| 本期任务 | 工具或接入方式 |
| --- | --- |
| 读取微信公众号或 ima 笔记 | 分别使用 TikHub 微信公众号 MCP 或可用的 ima 工具、分享链接。也可以直接提供正文和素材。 |
| 润色中文口播 | 可用时使用 `human-writing`，也可以使用内置口播规则。 |
| 生成豆包配音 | 使用项目内的 [lily-doubao-voice-clone](.agents/skills/lily-doubao-voice-clone/SKILL.md)，从安全配置读取 `DOUBAO_API_KEY`，并选择本人或已获授权的音色。已有配音可以直接导入。 |
| 初始化、处理音频与检查成片 | Python 3、FFmpeg、ffprobe。 |
| 渲染样片和成片 | Node.js、npm、Remotion，以及可用的 Chrome 或 Chromium。 |

工作流会按本期需求提示缺少的配置。需要另行获取的 Skills 见 [外部 Skill 清单](SKILL-DEPENDENCIES.md)。详细检查项见 [环境与离线口播](references/setup.md)。

## 从终端运行

在仓库根目录初始化单集：

```sh
python3 scripts/init_episode.py /path/to/project
```

填写该集的 `beats.json`，将分段配音按 ID 放入 `voice-segments/`，再生成定速音轨和时间戳：

```sh
python3 scripts/concat_audio.py /path/to/project/episodes/EP001 --rate 1.25
```

填写分镜后进入该集的 `remotion/` 目录，安装依赖并打开 Studio。确认样片后导出：

```sh
npm install
npm run studio
npm run render -- ../exports/final.mp4
```

回到仓库根目录，可运行 `scripts/qa_verify.sh <单集目录> <成片.mp4> <抽帧输出目录>` 检查规格和抽帧。字段和目录说明见 [单集数据契约](references/schemas.md)。
