---
name: lily-pexels
description: 按需从 Pexels 检索真实照片和视频，筛选并预览候选，下载已选素材及记录出处。适用于独立搜索或为 Lily 科普分镜补充实拍素材。
---

# Lily Pexels

单独搜索时接受主题、构图或画幅。由 Lily Asset Strategy 调用时，读取单集的 style.md、storyboard.json 和 asset-list.md，只查缺少合适素材的镜头。未配置 PEXELS_API_KEY 或服务不可用时，说明情况，继续使用已有或其他授权素材。

1. 把要表达的画面变成简短搜索词。中文可先提炼动作、物件、光线和场景，再用少量中英文查询补充。先按画幅、最低尺寸和时长筛选。
2. 从搜索结果挑 2–4 个候选，给出预览 URL、作者、原页和选择理由。使用可用的预览工具看缩略图；视频细看时，可对选定候选的本地副本按需用 FFmpeg 抽帧。检查内容、构图、光线及使用权。
3. 只下载确定要用的 ID。若用户已委托选材，按现有授权确定后可直接下载。先查 asset-list.md，复用已归档的同一类型与 ID。读取 [授权规则](references/license.md)。
4. 已有单集时，把来源、作者、授权、搜索词、本地路径和镜头 ID 写入已有 asset-list.md。独立使用时交付相同信息。画面意图与风格决定沿用上游素材策略。

在项目根目录运行：

```sh
python3 .agents/skills/lily-pexels/scripts/pexels.py search --type photo --query "family reading paperwork"
python3 .agents/skills/lily-pexels/scripts/pexels.py search --type video --query "hands turning paper" --orientation landscape --min-width 1920 --min-duration 4
python3 .agents/skills/lily-pexels/scripts/pexels.py download --type video --id <素材ID> --output <单集目录>/assets --query "hands turning paper"
```

配置、缓存与错误处理见 [API 说明](references/api.md)。
