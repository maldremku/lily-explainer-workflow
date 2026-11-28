#!/usr/bin/env python3
import argparse
import json
import subprocess
import tempfile
import wave
from pathlib import Path


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-nostdin", "-v", "error", "-y", *map(str, args)], check=True)


def main():
    parser = argparse.ArgumentParser(description="按 beats.json 顺序定速拼接配音")
    parser.add_argument("episode", type=Path)
    parser.add_argument("--rate", type=float, default=1.25)
    parser.add_argument("--gap-ms", type=int, default=300)
    parser.add_argument("--lufs", type=float, default=-19)
    args = parser.parse_args()
    if not 0.5 <= args.rate <= 2 or args.gap_ms < 0 or not -50 <= args.lufs <= -5:
        parser.error("rate 需在 0.5–2，gap-ms 非负，lufs 在 -50 至 -5")
    episode = args.episode
    beats = json.loads((episode / "beats.json").read_text())["beats"]
    ids = [beat["id"] for beat in beats]
    if not ids or len(ids) != len(set(ids)) or any(not x or not x.replace("-", "").replace("_", "").isalnum() for x in ids):
        parser.error("beats 需要合法且唯一的 ID")
    sample_rate = 48000
    gap_frames = args.gap_ms * sample_rate // 1000
    cursor, segments = 0, []
    with tempfile.TemporaryDirectory(dir=episode) as tmp:
        tmp = Path(tmp)
        with wave.open(str(tmp / "joined.wav"), "wb") as output:
            output.setparams((1, 2, sample_rate, 0, "NONE", "not compressed"))
            for index, segment_id in enumerate(ids):
                candidates = list((episode / "voice-segments").glob(f"{segment_id}.*"))
                if len(candidates) != 1:
                    parser.error(f"{segment_id} 需要恰好一个原始音频文件")
                ffmpeg("-i", candidates[0], "-af", f"atempo={args.rate}", "-ar", sample_rate,
                       "-ac", 1, "-c:a", "pcm_s16le", tmp / "segment.wav")
                if index:
                    output.writeframes(bytes(gap_frames * 2))
                    cursor += gap_frames
                start = cursor
                with wave.open(str(tmp / "segment.wav")) as segment:
                    frames = segment.getnframes()
                    if not frames:
                        parser.error(f"{segment_id} 的处理结果为空")
                    output.writeframes(segment.readframes(frames))
                    cursor += frames
                segments.append({"id": segment_id, "startMs": round(start * 1000 / sample_rate),
                                 "endMs": round(cursor * 1000 / sample_rate)})
        ffmpeg("-i", tmp / "joined.wav", "-af",
               f"loudnorm=I={args.lufs}:TP=-2:LRA=11,aresample={sample_rate},apad,atrim=end_sample={cursor}",
               "-ac", 1, "-c:a", "pcm_s16le", tmp / "voice.wav")
        with wave.open(str(tmp / "voice.wav")) as result:
            if result.getnframes() != cursor:
                raise RuntimeError("响度处理后的样本数发生变化")
        timing = {"audio": "voice.wav", "durationMs": round(cursor * 1000 / sample_rate),
                  "playbackRate": args.rate, "segments": segments}
        (tmp / "timing.json").write_text(json.dumps(timing, indent=2) + "\n")
        (tmp / "voice.wav").replace(episode / "voice.wav")
        (tmp / "timing.json").replace(episode / "timing.json")


if __name__ == "__main__":
    main()
