#!/usr/bin/env python3
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import sys
from tempfile import NamedTemporaryFile
import time
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlsplit
from urllib.request import HTTPRedirectHandler, Request, build_opener

API = "https://api.pexels.com/v1"
LICENSE = "https://www.pexels.com/license/"
CACHE_AGE = 24 * 60 * 60


def media_url(url):
    parts = urlsplit(url)
    host = parts.hostname or ""
    return (
        parts.scheme == "https" and parts.username is None and parts.password is None
        and parts.port in (None, 443)
        and (host == "pexels.com" or host.endswith(".pexels.com"))
    )


class RedirectPolicy(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        if req.has_header("Authorization") or not media_url(newurl):
            raise ValueError("Pexels 返回了不支持的重定向。")
        return super().redirect_request(req, fp, code, msg, headers, newurl)


def request(url, headers=None):
    opener = build_opener(RedirectPolicy())
    for attempt in range(2):
        try:
            return opener.open(Request(url, headers=headers or {}), timeout=20)
        except HTTPError as exc:
            exc.close()
            if exc.code not in (500, 502, 503, 504) or attempt:
                hints = {401: "检查 API Key", 403: "检查 API 权限", 404: "素材未找到",
                         429: "达到 API 限额，稍后再试或改用已有素材"}
                raise ValueError(f"Pexels HTTP {exc.code}。{hints.get(exc.code, '请稍后重试')}。") from None
        except (URLError, TimeoutError):
            if attempt:
                raise ValueError("连接 Pexels 超时或失败，可改用已有素材。") from None
        time.sleep(1)


def write_atomic(path, writer):
    path.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=path.parent, delete=False) as stream:
        temp = Path(stream.name)
        try:
            writer(stream)
            stream.close()
            temp.replace(path)
        finally:
            temp.unlink(missing_ok=True)


def api(path, cache, params=None):
    key = os.environ.get("PEXELS_API_KEY", "").strip()
    if not key:
        raise ValueError("未配置 PEXELS_API_KEY。")
    url = API + path + ("?" + urlencode(params) if params else "")
    name = hashlib.sha256((key + "\0" + url).encode()).hexdigest()
    cached = cache / (name + ".json")
    try:
        if time.time() - cached.stat().st_mtime < CACHE_AGE:
            return json.loads(cached.read_text())
    except (OSError, ValueError):
        pass
    with request(url, {"Authorization": key}) as response:
        data = json.load(response)
    write_atomic(cached, lambda out: out.write(json.dumps(data, ensure_ascii=False).encode()))
    return data


def metadata(item, kind):
    owner = item.get("user", {}) if kind == "video" else {}
    return {
        "provider": "Pexels", "type": kind, "id": item["id"], "source_url": item["url"],
        "author": owner.get("name") if kind == "video" else item.get("photographer"),
        "author_url": owner.get("url") if kind == "video" else item.get("photographer_url"),
        "license": "Pexels License", "license_url": LICENSE,
        "width": item["width"], "height": item["height"],
        "duration": item.get("duration"),
        "preview_url": item.get("image") if kind == "video" else item["src"].get("medium"),
    }


def search(args):
    query = " ".join(args.query.split())
    if not query:
        raise ValueError("搜索词不能为空。")
    params = {"query": query, "page": args.page, "per_page": args.limit}
    if args.orientation:
        params["orientation"] = args.orientation
    if args.locale:
        params["locale"] = args.locale
    if args.color:
        if args.type != "photo":
            raise ValueError("颜色筛选仅适用于图片。")
        params["color"] = args.color
    endpoint = "/videos/search" if args.type == "video" else "/search"
    data = api(endpoint, args.cache_dir, params)
    items = data["videos" if args.type == "video" else "photos"]
    candidates = {}
    for item in items:
        if args.min_duration and (item.get("duration") or 0) < args.min_duration:
            continue
        if item["width"] < args.min_width or item["height"] < args.min_height:
            continue
        candidates[item["id"]] = metadata(item, args.type)
    return {"query": query, "page": args.page, "has_more": bool(data.get("next_page")),
            "candidates": list(candidates.values())}


def download(args):
    endpoint = "/videos/videos/" if args.type == "video" else "/photos/"
    item = api(endpoint + str(args.id), args.cache_dir)
    result = metadata(item, args.type)
    if args.type == "video":
        versions = [v for v in item["video_files"]
                    if v.get("file_type") == "video/mp4" and v.get("width") and v.get("height")]
        if not versions:
            raise ValueError("该素材没有可下载的 MP4 版本。")
        # Use the largest version up to 1080p, or the next available larger version.
        versions.sort(key=lambda v: v["width"] * v["height"])
        suitable = [v for v in versions if min(v["width"], v["height"]) <= 1080]
        version = suitable[-1] if suitable else versions[0]
        url = version["link"]
        result.update(width=version["width"], height=version["height"])
        extensions = {"video/mp4": ".mp4"}
    else:
        url = item["src"]["original"]
        extensions = {"image/jpeg": ".jpg", "image/png": ".png", "image/webp": ".webp"}
    downloaded = sorted(path for path in args.output.glob(f"pexels-{args.type}-{args.id}.*")
                        if path.suffix in (".jpg", ".png", ".webp", ".mp4")
                        and path.is_file() and path.stat().st_size)
    if downloaded:
        return {**result, "local_path": str(downloaded[0]), "reused": True, "query": args.query}
    if not media_url(url):
        raise ValueError("素材地址不属于受支持的 Pexels CDN。")
    with request(url) as response:
        extension = extensions.get(response.headers.get_content_type())
        if not extension:
            raise ValueError("Pexels 返回了不支持的素材类型。")
        target = args.output / f"pexels-{args.type}-{args.id}{extension}"

        def copy(out):
            shutil.copyfileobj(response, out)
            expected = response.headers.get("Content-Length")
            if not out.tell() or (expected is not None and out.tell() != int(expected)):
                raise ValueError("素材下载不完整。")

        write_atomic(target, copy)
    return {**result, "local_path": str(target), "reused": False, "query": args.query}


def main():
    parser = argparse.ArgumentParser(description="Lily Pexels 素材检索")
    parser.add_argument("--cache-dir", type=Path, default=Path(".cache/lily-pexels"))
    commands = parser.add_subparsers(dest="command", required=True)
    find = commands.add_parser("search")
    get = commands.add_parser("download")
    for command in (find, get):
        command.add_argument("--type", required=True, choices=("photo", "video"))
    find.add_argument("--query", required=True)
    find.add_argument("--orientation", choices=("landscape", "portrait", "square"))
    find.add_argument("--locale")
    find.add_argument("--color")
    find.add_argument("--limit", type=int, default=12)
    find.add_argument("--page", type=int, default=1)
    find.add_argument("--min-height", type=int, default=0)
    find.add_argument("--min-width", type=int, default=0)
    find.add_argument("--min-duration", type=int, default=0)
    get.add_argument("--id", type=int, required=True)
    get.add_argument("--output", type=Path, required=True)
    get.add_argument("--query", help="把筛选时用的关键词带入输出")
    args = parser.parse_args()
    if args.command == "search":
        if not 1 <= args.limit <= 80 or args.page < 1 or min(args.min_height, args.min_width, args.min_duration) < 0:
            parser.error("limit 应为 1–80，页码应为正数，最小时长和尺寸应为非负数。")
        if args.min_duration and args.type != "video":
            parser.error("时长筛选仅适用于视频。")
    elif args.id < 1:
        parser.error("素材 ID 应为正数。")
    try:
        result = search(args) if args.command == "search" else download(args)
        print(json.dumps(result, ensure_ascii=False, indent=2))
    except (OSError, ValueError, KeyError, TypeError) as exc:
        parser.exit(1, f"Pexels 操作失败：{exc}\n")


if __name__ == "__main__":
    main()
