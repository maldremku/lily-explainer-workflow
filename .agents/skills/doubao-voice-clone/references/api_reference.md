# 豆包语音合成 / 声音复刻 API 参考

来源：火山引擎豆包语音官方文档（docs.volcengine.com / volcengine.com/docs/DoubaoVoice）。

## 1. 音色查询

`POST https://openspeech.bytedance.com/api/v3/tts/get_voice`

请求头：`Content-Type: application/json`、`X-Api-Key`、`X-Api-Request-Id`（uuid）
请求体：`{"speaker_id": "S_EXAMPLE"}`

关键返回字段：
- `status`：2 或 4 可调用合成
- `speaker_status[].model_type`：1=ICL1.0，2=DiT标准版，3=DiT还原版，5=ICL2.0（复刻 2.0）
- `available_training_times`：剩余复刻次数
- `version`：V1 / V3

## 2. 语音合成（单向流式 HTTP）

`POST https://openspeech.bytedance.com/api/v3/tts/unidirectional`

### 请求头

| Header | 必选 | 说明 |
| --- | --- | --- |
| X-Api-Key | 是 | 控制台 API Key |
| X-Api-Resource-Id | 是 | `seed-icl-2.0`（复刻 2.0，含还原模式）/ `seed-icl-1.0` / `seed-tts-2.0`（预置音色） |
| X-Api-Request-Id | 是 | uuid 随机字符串 |
| Content-Type | 是 | `application/json` |
| Connection | 否 | `keep-alive` |

### 请求体

```json
{
  "req_params": {
    "text": "待合成文本",
    "speaker": "S_EXAMPLE",
    "tone_fidelity": true,
    "audio_params": {
      "format": "mp3",
      "sample_rate": 24000,
      "speech_rate": 0,
      "loudness_rate": 0
    }
  }
}
```

核心参数：

- `text`：待合成文本（必填）
- `speaker`：音色 ID（必填）。复刻音色为 `S_` 开头；预置音色为 `zh_xxx` 等
- `tone_fidelity`：**还原模式开关**，默认 false。开启后模型尽可能还原上传 prompt 音频的音色和说话风格（情感、韵律、口音等）。**仅适用于豆包声音复刻大模型 2.0 音色**，仅支持同语种，不支持双向流接口
- `audio_params.format`：`mp3` / `pcm` / `ogg_opus` / `wav`，默认 mp3；流式推荐 pcm，不建议 wav
- `audio_params.sample_rate`：24000 默认，范围 8000~48000
- `audio_params.speech_rate`：语速，默认 0，范围 [-50,100]，100=2倍速
- `audio_params.loudness_rate`：音量，默认 0，范围 [-50,100]
- `additions`：JSON 序列化字符串，可放 `silence_duration`（句尾静音 ms）、`pronunciation_dict`（发音词典）等

### 响应

流式 JSON 行，逐行解析：

- `code=0`：音频分片，`data` 为 base64 编码音频，需拼接所有分片的 data
- `code=20000000` + `message=OK`：流结束标记（**正常，非错误**）
- 其他 code：失败，参考错误码文档

### 关于「还原版」的两个概念

1. **DiT 还原版（model_type=3）**：音色训练/注册阶段的模型类型，还原口音、语速等风格。需在音色注册时指定 `model_types=[3]`。
2. **还原模式（tone_fidelity=true）**：合成阶段的开关，声音复刻 2.0 专属，还原音色与说话风格。日常说「用还原版配音」通常指此模式，配合 `X-Api-Resource-Id: seed-icl-2.0` 使用。

若音色只有 ICL1.0（model_type=1）而无 ICL2.0，则 `tone_fidelity` 不生效，应改用 `seed-icl-1.0` 资源合成。

## 3. 音色注册（如需新建音色）

`POST https://openspeech.bytedance.com/api/v3/tts/voice_clone`

请求头同上。请求体：
- `speaker_id`：唯一音色代号（音色库获取）
- `audio.data`：参考音频 base64（wav/mp3/ogg/m4a/aac/pcm，≤10MB）
- `audio.format`：音频格式
- `language`：0=中文，1=英文等
- `model_types`：数组，1=ICL1.0，2=DiT标准版，3=DiT还原版，4=ICL2.0
- `extra_params.demo_text`：试听文本（4~300字）
- `extra_params.disable_volume_normalization`：关闭音量归一化可提升相似度

返回 `speaker_status[].model_type` 标明训练出的版本；`status=2` 表示训练成功。

**注意**：后付费音色首次合成即「转正」并收取音色槽位费，务必先试听满意再正式合成。

## 4. 鉴权说明

- **新版控制台**：仅 `X-Api-Key`（本 Skill 采用）
- **旧版控制台**：`X-Api-App-Id` + `X-Api-Access-Key`，逐步下线，不推荐
- API Key 从控制台「API Key 管理」获取

## 5. 常见错误

| 现象 | 原因 / 处理 |
| --- | --- |
| `code=20000000` 被当失败 | 这是流结束标记，按成功处理 |
| 还原模式无效 | 音色不支持 ICL2.0，或 resource-id 非 `seed-icl-2.0` |
| 45001109 WERError | 训练文本与音频不一致（注册阶段） |
| 401 / 鉴权失败 | API Key 错误或未开通对应模型服务 |
| 返回空音频 | 检查 text 非空、speaker 正确、音色 status=2/4 |
