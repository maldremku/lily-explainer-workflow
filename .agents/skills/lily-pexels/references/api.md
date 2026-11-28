# Pexels API 接入

申请 API Key 后，通过安全配置提供 PEXELS_API_KEY。Python 3 标准库即可运行。项目缓存默认写入 .cache/lily-pexels，缓存 API 响应 24 小时。FFmpeg 只用于按需抽帧预览。 [Pexels API Key](https://www.pexels.com/api/)

| 能力 | 官方 GET 接口 |
| --- | --- |
| 搜索照片 | https://api.pexels.com/v1/search |
| 搜索视频 | https://api.pexels.com/v1/videos/search |
| 照片详情 | https://api.pexels.com/v1/photos/:id |
| 视频详情 | https://api.pexels.com/v1/videos/videos/:id |

搜索支持分页、画幅和 locale，照片另支持颜色。最低像素与视频时长按返回字段筛选。结果为空时可放宽画幅或改关键词。超时和临时服务器错误最多重试一次。遇到 401、403 或 429，按提示检查配置或换用已有素材。 [API 文档](https://www.pexels.com/api/documentation/) · [Pexels 缓存建议](https://help.pexels.com/hc/en-us/articles/900006470063-What-steps-can-I-take-to-avoid-hitting-the-rate-limit)
