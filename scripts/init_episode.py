#!/usr/bin/env python3
import argparse
import json
import shutil
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description="初始化下一期 Lily 单集")
    parser.add_argument("root", type=Path, help="项目根目录")
    args = parser.parse_args()
    episodes = args.root / "episodes"
    episodes.mkdir(parents=True, exist_ok=True)
    number = 1
    while True:
        episode = episodes / f"EP{number:03d}"
        if (args.root / episode.name).exists():
            number += 1
            continue
        try:
            episode.mkdir()
            break
        except FileExistsError:
            number += 1
    for name in ("topic", "article", "style", "asset-policy", "script", "asset-list", "review"):
        (episode / f"{name}.md").write_text(f"# {name}\n", encoding="utf-8")
    for name, data in {
        "beats": {"beats": []},
        "timing": {"audio": "voice.wav", "durationMs": 0, "playbackRate": 1.25, "segments": []},
        "storyboard": {"canvas": {"width": 1920, "height": 1080, "fps": 30}, "scenes": []},
    }.items():
        (episode / f"{name}.json").write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")
    for name in ("voice-segments", "assets", "exports"):
        (episode / name).mkdir()
    starter = Path(__file__).resolve().parents[1] / "assets" / "remotion-starter"
    shutil.copytree(starter, episode / "remotion")
    print(episode)


if __name__ == "__main__":
    main()
