# Lily Explainer Workflow 的 Skill 依赖

## 按需获取

### human-writing

用于润色中文口播，让台词更接近日常说话。需要使用时，下载完整的 Skill 目录并放入本项目的 `.agents/skills/human-writing/`，保留随附文件。也可以直接使用项目的离线口播规则。 [human-writing 仓库](https://github.com/KKKKhazix/human-writing)

### video-storyboard（SkillMe）

用于 Remotion 路线的镜头设计，按需获取。将 SkillMe 的 `skills/video-storyboard/` 目录放入本项目的 `.agents/skills/video-storyboard/`，保留 MIT 许可证。试用时以本期 `style.md` 决定画面表达，以定稿配音的 `timing.json` 确定镜头时间，再将镜头表整理成 Lily 的 `storyboard.json`。 [SkillMe 的 video-storyboard](https://github.com/SkillMedev/skills/tree/main/skills/video-storyboard) · [MIT 许可证](https://github.com/SkillMedev/skills/blob/main/LICENSE)

## 随项目提供

- [lily-creative-style](skills/lily-creative-style/SKILL.md) 用于选择和记录创作风格。
- [lily-asset-strategy](skills/lily-asset-strategy/SKILL.md) 用于按分镜规划和登记素材。
- [lily-doubao-voice-clone](.agents/skills/lily-doubao-voice-clone/SKILL.md) 用于豆包复刻音色配音，使用时需配置 `DOUBAO_API_KEY` 和已获授权的音色。

- [lily-pexels](.agents/skills/lily-pexels/SKILL.md) 是随项目提供的 **可选（Optional）** Skill。需要用 Pexels 检索素材时配置 `PEXELS_API_KEY`。

微信和 ima 接入、图像生成、Python、Node.js、Remotion 和 FFmpeg 的配置见 [环境说明](references/setup.md)。
