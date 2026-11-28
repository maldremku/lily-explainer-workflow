#!/usr/bin/env python3
"""按台词时间线把逐句配音拼成一条完整音轨，可覆盖视频原音轨。

处理内容：
1. 读取 TSV 中每句起点；
2. 检测每句音频实际时长，超过可用区间的句子做轻微 atempo 变速以贴合原节奏；
3. 按起点 adelay 对齐、统一音量、限幅；
4. amix 混音、补静音、裁切到指定总时长。

用法：
    python3 build_track.py --tsv lines.tsv --indir audio --output narration.wav \
        --total 79.0 --prefix vo_ --ext mp3

依赖：ffmpeg（默认取环境变量 FFMPEG，其次 PATH 中的 ffmpeg，再次 /tmp/ffmpeg）。
"""
import argparse
import os
import re
import shutil
import subprocess
import sys


def find_ffmpeg(explicit):
    if explicit:
        return explicit
    for candidate in (os.environ.get("FFMPEG"), shutil.which("ffmpeg"), "/tmp/ffmpeg"):
        if candidate and os.path.exists(candidate):
            return candidate
    sys.exit("未找到 ffmpeg，请用 --ffmpeg 指定路径")


def probe_duration(ffmpeg, path):
    """探测音频时长（秒）。ffmpeg -i 返回非零退出码属正常现象。"""
    result = subprocess.run([ffmpeg, "-hide_banner", "-i", path],
                            capture_output=True, text=True)
    out = (result.stdout or "") + (result.stderr or "")
    match = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", out)
    if not match:
        raise RuntimeError(f"无法探测时长：{path}")
    return int(match.group(1)) * 3600 + int(match.group(2)) * 60 + float(match.group(3))


def read_lines(path):
    rows = []
    with open(path, encoding="utf-8") as handle:
        for line in handle:
            line = line.rstrip("\n")
            if not line.strip() or line.lstrip().startswith("#"):
                continue
            parts = line.split("\t")
            if len(parts) < 2:
                raise ValueError(f"TSV 字段不足（需要 idx/start）：{line[:60]}")
            rows.append((parts[0].strip(), float(parts[1])))
    return rows


def main():
    parser = argparse.ArgumentParser(description="按时间线拼接配音音轨")
    parser.add_argument("--tsv", required=True, help="台词 TSV（idx/start/text）")
    parser.add_argument("--indir", required=True, help="逐句音频所在目录")
    parser.add_argument("--output", required=True, help="输出音轨 wav 路径")
    parser.add_argument("--total", type=float, required=True, help="总时长（秒）")
    parser.add_argument("--prefix", default="vo_", help="逐句音频文件名前缀")
    parser.add_argument("--ext", default="mp3", help="逐句音频扩展名")
    parser.add_argument("--volume", type=float, default=1.25, help="整体音量增益")
    parser.add_argument("--gap", type=float, default=0.1, help="句间预留缓冲（秒）")
    parser.add_argument("--ffmpeg", default=None, help="ffmpeg 路径")
    args = parser.parse_args()

    ffmpeg = find_ffmpeg(args.ffmpeg)
    rows = read_lines(args.tsv)
    n = len(rows)
    starts = [start for _, start in rows]

    inputs, filters = [], []
    for i, (idx, start) in enumerate(rows):
        path = os.path.join(args.indir, f"{args.prefix}{idx}.{args.ext}")
        if not os.path.exists(path):
            sys.exit(f"缺少音频文件：{path}")
        inputs.extend(["-i", path])

        duration = probe_duration(ffmpeg, path)
        next_start = starts[i + 1] if i + 1 < n else args.total
        available = next_start - start - args.gap
        tempo = duration / available if available > 0 and duration > available else 1.0
        tempo_tag = f"atempo={tempo:.4f}," if tempo > 1.001 else ""
        delay = int(round(start * 1000))
        filters.append(
            f"[{i}:a]{tempo_tag}adelay={delay}|{delay},"
            f"volume={args.volume},alimiter=limit=0.95[a{i}]"
        )
        print(f"{idx}: 时长={duration:.2f}s 可用={available:.2f}s 变速={tempo:.4f}")

    mix = "".join(f"[a{i}]" for i in range(n))
    mix += (f"amix=inputs={n}:duration=longest:normalize=0,"
            f"apad,atrim=0:{args.total:.2f}[out]")
    graph = ";".join(filters) + ";" + mix

    cmd = [ffmpeg, "-hide_banner", "-loglevel", "error", "-y"] + inputs + \
          ["-filter_complex", graph, "-map", "[out]", "-ar", "24000", "-ac", "1", args.output]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(f"ffmpeg 拼接失败：{result.stderr[:800]}")

    print(f"音轨已生成：{args.output}（时长 {args.total:.2f}s）")


if __name__ == "__main__":
    main()
