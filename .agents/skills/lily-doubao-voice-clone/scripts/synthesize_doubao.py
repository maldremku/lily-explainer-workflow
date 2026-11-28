#!/usr/bin/env python3
"""用豆包声音复刻音色逐句合成语音（HTTP Chunked 单向流式接口）。

- API Key 从环境变量读取，不写入文件；默认变量名 DOUBAO_API_KEY。
- 逐句合成，输出每句音频文件；音频分片以 JSON 行流式返回，需拼接 data 字段。
- 还原模式：tone_fidelity=true（声音复刻 2.0 专属，还原音色/口音/韵律/风格）。

用法：
    DOUBAO_API_KEY=xxx python3 synthesize_doubao.py \
        --tsv lines.tsv --outdir audio --speaker S_xxxxxxxx

台词 TSV 格式（Tab 分隔，# 开头为注释）：
    01<TAB>0.5<TAB>给娃买保险，先别急着下手。
    02<TAB>8.5<TAB>第一件，重疾险，它赔的是现金。
"""
import argparse
import base64
import json
import os
import sys
import urllib.request
import uuid

URL = "https://openspeech.bytedance.com/api/v3/tts/unidirectional"


def synthesize(text, api_key, speaker, resource_id, tone_fidelity,
               fmt="mp3", sample_rate=24000, speech_rate=None, loudness_rate=None):
    """合成单句，返回音频字节。"""
    req_params = {
        "text": text,
        "speaker": speaker,
        "audio_params": {"format": fmt, "sample_rate": sample_rate},
    }
    if tone_fidelity:
        req_params["tone_fidelity"] = True
    if speech_rate is not None:
        req_params["audio_params"]["speech_rate"] = speech_rate
    if loudness_rate is not None:
        req_params["audio_params"]["loudness_rate"] = loudness_rate

    payload = {"req_params": req_params}
    request = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "X-Api-Key": api_key,
            "X-Api-Resource-Id": resource_id,
            "X-Api-Request-Id": str(uuid.uuid4()),
            "Content-Type": "application/json",
            "Connection": "keep-alive",
        },
    )
    chunks = []
    with urllib.request.urlopen(request, timeout=120) as resp:
        raw = resp.read().decode("utf-8", "ignore")
    for line in raw.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except Exception:
            continue
        # code=0 为音频分片；code=20000000 + message=OK 为流结束标记
        code = obj.get("code")
        if code in (0, None, 20000000):
            if obj.get("data"):
                chunks.append(base64.b64decode(obj["data"]))
        else:
            raise RuntimeError(f"合成失败 code={code} message={obj.get('message')}")
    if not chunks:
        raise RuntimeError("接口未返回音频数据")
    return b"".join(chunks)


def read_lines(path):
    rows = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 3:
                raise ValueError(f"TSV 行字段不足（需要 idx/start/text）：{line[:60]}")
            rows.append((parts[0].strip(), parts[1].strip(), "\t".join(parts[2:])))
    return rows


def main():
    parser = argparse.ArgumentParser(description="豆包声音复刻逐句合成")
    parser.add_argument("--tsv", required=True, help="台词 TSV（idx/start/text）")
    parser.add_argument("--outdir", required=True, help="音频输出目录")
    parser.add_argument("--speaker", required=True, help="音色 ID，如 S_xxxxxxxx")
    parser.add_argument("--resource-id", default="seed-icl-2.0",
                        help="资源版本：seed-icl-2.0（含还原模式）/ seed-icl-1.0")
    parser.add_argument("--no-restore", action="store_true",
                        help="关闭还原模式 tone_fidelity（默认开启）")
    parser.add_argument("--api-key-env", default="DOUBAO_API_KEY",
                        help="存放 API Key 的环境变量名")
    parser.add_argument("--format", default="mp3", help="输出音频格式，默认 mp3")
    parser.add_argument("--sample-rate", type=int, default=24000, help="采样率，默认 24000")
    parser.add_argument("--speech-rate", type=int, default=None, help="语速 [-50,100]")
    parser.add_argument("--loudness-rate", type=int, default=None, help="音量 [-50,100]")
    parser.add_argument("--prefix", default="vo_", help="输出文件名前缀")
    args = parser.parse_args()

    api_key = os.environ.get(args.api_key_env, "")
    if not api_key:
        sys.exit(f"请先设置环境变量 {args.api_key_env}")

    rows = read_lines(args.tsv)
    os.makedirs(args.outdir, exist_ok=True)
    for idx, start, text in rows:
        output = os.path.join(args.outdir, f"{args.prefix}{idx}.{args.format}")
        print(f"[{idx}] 合成中（{len(text)}字）：{text[:24]}...", flush=True)
        audio = synthesize(
            text, api_key, args.speaker, args.resource_id,
            tone_fidelity=not args.no_restore,
            fmt=args.format, sample_rate=args.sample_rate,
            speech_rate=args.speech_rate, loudness_rate=args.loudness_rate,
        )
        with open(output, "wb") as handle:
            handle.write(audio)
        print(f"[{idx}] 已保存 {output}（{len(audio)} bytes）", flush=True)


if __name__ == "__main__":
    main()
