# 环境与离线口播

获取外部 Skill 时，按 [外部 Skill 清单（TXT）](../SKILL-DEPENDENCIES.txt) 配置本项目所需的目录。

按本期所需检查 TikHub 微信公众号 MCP 或 ima 接入、human-writing、豆包复刻服务的安全凭证和授权音色。支持用户直接提供文章、素材和配音。初始化与音轨脚本使用 Python 3，渲染使用 Node.js、npm、Remotion 和 Chromium，音频处理与验证使用 FFmpeg、ffprobe。逐句对齐优先用可用的配音时间戳或 ASR。需要 AI 素材加工时再检查对应工具。

human-writing 不可用时，将口播写成易读短句，长括注改为独立句，数字和缩写转为读得出的形式。按语义留气口和停顿，保留事实限定，朗读检查拗口和歧义。
