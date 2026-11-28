---
name: lily-doubao-voice-clone
description: 豆包音色复制 Skill。使用火山引擎豆包声音复刻（ICL）音色，把任意文本/台词稿合成为还原版配音，并按时间线对齐拼接成完整音轨，可替换视频原音轨。当用户要求「用豆包音色配音/换配音」「声音复刻」「音色克隆」「还原版配音」「把某段配音换成我的音色」，或提供了豆包 API Key、音色 ID（S_ 开头）并要求合成语音时使用。涉及豆包语音合成、音色复制、配音替换、旁白生成场景均适用。
agent_created: true
---

# 豆包音色复制 Skill

## Overview

把一段文本/台词稿用火山引擎豆包「声音复刻」音色合成为配音，支持**还原模式**（还原音色、口音、韵律、说话风格），并按时间线对齐拼成完整音轨，用于替换视频音轨或单独交付音频。

典型用途：视频换配音、旁白生成、把已有口播稿换成指定音色。

## 前置条件

用户需提供两项凭证（缺一不可）：

| 项目 | 说明 | 示例 |
| --- | --- | --- |
| API Key | 火山引擎控制台 > API Key 管理 | `2d5872b2-...` |
| 音色 ID | 音色库中复刻音色的 speaker_id | `S_EXAMPLE` |

**安全要求**：API Key 只通过环境变量传给脚本（`DOUBAO_API_KEY=xxx`），**绝不写入任何文件、日志或代码**。通过安全配置把密钥注入环境，避免把值写入命令、日志或项目文件。

## 在 Lily 项目中配音

从单集 `beats.json` 按顺序生成 TSV。第一列保留段落 ID（如 S01），第二列可填 0，第三列是台词。用已配置的音色 ID 调用脚本，设置 `--outdir <单集目录>/voice-segments --prefix ""`，输出与段落 ID 同名的原始音频。再用仓库的 `scripts/concat_audio.py` 定速、拼接和生成时间戳。下文按固定时间点拼接的方法适用于独立换音轨任务。

## 工作流

### 第 0 步：确认音色可用（可选但推荐）

查询音色状态，确认 `status=2` 或 `4` 且包含所需模型版本：

```bash
curl -sS -X POST "https://openspeech.bytedance.com/api/v3/tts/get_voice" \
  -H "Content-Type: application/json" \
  -H "X-Api-Key: $DOUBAO_API_KEY" \
  -H "X-Api-Request-Id: $(uuidgen)" \
  -d '{"speaker_id":"<音色ID>"}'
```

返回的 `speaker_status` 中 `model_type`：1=ICL1.0，5=ICL2.0（新控制台复刻 2.0）。**还原模式 `tone_fidelity` 仅对 ICL2.0 生效**，音色需包含 model_type=5。

### 第 1 步：准备台词 TSV

Tab 分隔三列：`序号 / 起点秒数 / 文本内容`。起点秒数决定该句在音轨中的出现时间。

```
01	0.5	给娃买保险，先别急着下手。说白了就三件事。
02	8.5	第一件，重疾险，它赔的是现金。
```

### 第 2 步：逐句合成

```bash
python3 scripts/synthesize_doubao.py \
  --tsv <台词.tsv> --outdir <输出目录> --speaker <音色ID>
```

- 默认开启还原模式（`tone_fidelity=true`）；如用户明确不要还原版，加 `--no-restore`。
- 可用 `--speech-rate` / `--loudness-rate` 调语速音量（范围 -50~100），一般留默认值。
- 输出每句一个 mp3 文件，前缀默认 `vo_`。

### 第 3 步：按时间线拼接音轨

```bash
python3 scripts/build_track.py \
  --tsv <台词.tsv> --indir <上步输出目录> --output <完整音轨.wav> \
  --total <视频总时长秒数> --prefix vo_ --ext mp3
```

脚本自动检测每句实际时长，对超出可用区间的句子轻微 `atempo` 变速贴合原节奏，统一音量、限幅、补静音到指定总时长。

### 第 4 步：替换视频音轨（如需）

对无声底版或原视频（视频流直接拷贝，画质无损）：

```bash
ffmpeg -y -i <视频.mp4> -i <完整音轨.wav> \
  -c:v copy -c:a aac -b:a 192k -map 0:v:0 -map 1:a:0 \
  -shortest -movflags +faststart <输出.mp4>
```

若原视频带音乐/原配音，先用 `ffmpeg -i in.mp4 -c:v copy -an silent.mp4` 去掉音轨再做第 4 步。

### 第 5 步：验证

- 用 `ffmpeg -i` 确认时长与轨道数；
- 对比成品音轨与拼接源音轨的 `volumedetect` mean/max音量应一致；
- 抽取画面帧确认字幕/画面状态符合用户要求。

## API 关键参数

完整说明见 `references/api_reference.md`。要点：

- 接口：`POST https://openspeech.bytedance.com/api/v3/tts/unidirectional`
- 请求头：`X-Api-Key`、`X-Api-Resource-Id`（`seed-icl-2.0` 或 `seed-icl-1.0`）、`X-Api-Request-Id`（uuid）
- 请求体核心：`req_params.text`、`req_params.speaker`、`req_params.tone_fidelity=true`、`req_params.audio_params{format,sample_rate,speech_rate,loudness_rate}`
- 响应：流式 JSON 行，`code=0` 携带 base64 音频分片，`code=20000000 message=OK` 为结束标记

## 已知坑

1. **结束标记被误判为失败**：流末行 `code=20000000 message=OK` 是正常结束，不是错误码，脚本已处理。
2. **ffmpeg 探测时长返回非零**：`ffmpeg -i` 只探测信息时退出码为 1 属正常，需捕获输出而非依赖退出码。
3. **还原模式校验**：开启/关闭 `tone_fidelity` 的音频应不同（MD5 不同）；若相同说明参数未生效，检查音色是否支持 ICL2.0。
4. **音轨时长不足**：`amix` 后需 `apad,atrim=0:<总时长>` 补足静音，否则音轨比视频短。
5. **zsh 变量展开**：shell 中 `$(cat file)` 存多参数不会自动分词，用 Python `subprocess` 传参列表更可靠。
6. **字幕是否保留**：若用户要求「不要字幕」，导出前确认画面无叠加字幕轨；剪纸场景自带的文字属画面内容，需单独说明。
