#!/bin/sh
set -eu
if [ "$#" -ne 3 ]; then
    echo "用法: qa_verify.sh 单集目录 成片.mp4 抽帧输出目录" >&2
    exit 2
fi
python3 - "$@" <<'PY'
import json
import subprocess
import sys
from fractions import Fraction
from pathlib import Path

episode, video, output = map(Path, sys.argv[1:])
story = json.loads((episode / "storyboard.json").read_text())
timing = json.loads((episode / "timing.json").read_text())
probe = json.loads(subprocess.check_output([
    "ffprobe", "-v", "error", "-show_streams", "-of", "json", str(video)
]))
try:
    picture = next(s for s in probe["streams"] if s["codec_type"] == "video")
    audio = next(s for s in probe["streams"] if s["codec_type"] == "audio")
    canvas = story["canvas"]
    if (picture["width"], picture["height"], Fraction(picture["avg_frame_rate"])) != (
        canvas["width"], canvas["height"], canvas["fps"]
    ):
        raise ValueError("分辨率或帧率与 storyboard.json 不一致")
    if abs(float(picture["duration"]) - float(audio["duration"])) >= 0.1:
        raise ValueError("音视频时长相差至少 100ms")
    if abs(float(picture["duration"]) * 1000 - timing["durationMs"]) >= 100:
        raise ValueError("输出时长与最终音频时间轴不一致")
except (StopIteration, KeyError, ValueError) as exc:
    sys.exit(f"成片检查失败（{exc or '缺少音轨或视频轨'}）")

if not story["scenes"]:
    sys.exit("成片检查失败（没有场景）")
output.mkdir(parents=True, exist_ok=True)
for index, scene in enumerate(story["scenes"], 1):
    midpoint = (scene["startMs"] + scene["endMs"]) / 2000
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", "-ss", str(midpoint),
                    "-i", str(video), "-frames:v", "1", str(output / f"{index:03d}.png")],
                   check=True)
print(f"规格通过，已抽取 {len(story['scenes'])} 个镜头中段")
PY
