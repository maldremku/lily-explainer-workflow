# 单集数据契约

新建单集使用 `episodes/EPxxx/`。续做时沿用已有目录。Markdown 文件包括 topic、article、style、asset-policy、script、asset-list 和 review。配音分段原件放在 voice-segments，定速母带为 voice.wav。单集根目录保存以下三个 JSON。可编辑 Remotion 工程放在 remotion，样片与成片放在 exports。

时间统一为整数毫秒，区间左闭右开。最终音频是时间基准。数字 ID 禁止重排，字符串 ID 用于跨文件关联。

| 文件 | 最小结构 |
| --- | --- |
| beats.json | `{"beats":[{"id":"S01","text":"口播正文"}]}`。每个 ID 唯一，按口播顺序。 |
| timing.json | `{"audio":"voice.wav","durationMs":3000,"playbackRate":1.25,"segments":[{"id":"S01","startMs":0,"endMs":3000}],"cues":[{"segmentId":"S01","startMs":0,"endMs":2800,"text":"口播正文"}]}`。cues 为可选逐句或逐词时间戳，按起点排序。段落和 cue 不得超出实际音频。 |
| storyboard.json | `{"canvas":{"width":1920,"height":1080,"fps":30},"scenes":[{"id":"SC01","segmentId":"S01","startMs":0,"endMs":3000,"title":"主题","body":"画面文案"}]}`。场景按起点排序且无重叠，覆盖全片。多个镜头可以关联同一段。可加 assetIds、visual、transition 和以最终音频计时的 triggerMs。 |

旧单集若已有兼容字段，保留原文件并为模板生成适配副本。旧工程的段内估时可以用于草稿，交付前记录对齐方式。重新定速时从原始分段构建母带，再更新 cues 和分镜。
