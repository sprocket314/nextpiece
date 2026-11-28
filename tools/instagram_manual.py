#!/usr/bin/env python3
"""Post a picture, a carousel or a Reel to Instagram that is not a blog post, e.g. a product launch.

Run by .github/workflows/instagram-manual.yml (Actions tab > Post to Instagram > Run workflow):

    python3 tools/instagram_manual.py instagram/<folder> --base-url URL [--publish]

A post is a folder under instagram/ holding:
  - its pictures: JPEG, posted in file-name order (01.jpg, 02.jpg, ...), 1 to 10 of them, all
    the same shape, between 4:5 and 1.91:1, 320 to 1440 px wide (tools/instagram_slides.py
    makes them)
  - or, for a Reel, one MP4 (H.264 + AAC, 9:16 is best, 3 s to 15 min) and optionally cover.jpg,
    the picture shown in the grid (it is cropped to 3:4 there, so keep its middle clear of the edges)
  - caption.txt: posted as written (at most 2200 characters, 30 hashtags, 20 @mentions)
  - alt.txt (optional): one line per picture, read out by screen readers

Without --publish it only checks: Instagram fetches every picture and builds the post, but
nothing appears on the account. With --publish it posts, then writes posted.json in the folder
(permalink, id, time); a folder with posted.json is never posted again.

--base-url is where Instagram can fetch the folder's files from: the workflow passes the raw
GitHub address of the commit it runs on. Raw GitHub serves MP4 as application/octet-stream, so a
Reel is fetched from --video-base-url instead: jsDelivr's copy of the same commit, which serves it
as video/mp4. Uses the same token and account as the blog's posts
(IG_ACCESS_TOKEN, IG_USER_ID); without a token it only checks the folder.
"""
import argparse
import json
import os
import re
import struct
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from instagram_post import MAX_CAPTION, MAX_TAGS, ApiError, call, find_account, wait_for_image  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent


def jpeg_size(path):
    """(width, height) from a JPEG's frame header, without an image library."""
    data = path.read_bytes()
    if data[:2] != b"\xff\xd8":
        raise ValueError(f"{path.name} is not a JPEG")
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker == 0xFF or marker == 0x01 or 0xD0 <= marker <= 0xD8:
            i += 1 if marker == 0xFF else 2
            continue
        if 0xC0 <= marker <= 0xCF and marker not in (0xC4, 0xC8, 0xCC):
            h, w = struct.unpack(">HH", data[i + 5:i + 9])
            return w, h
        i += 2 + struct.unpack(">H", data[i + 2:i + 4])[0]
    raise ValueError(f"{path.name}: no frame header found")


def mp4_info(path):
    """(seconds, width, height) from an MP4's moov box, without ffprobe."""
    data = path.read_bytes()

    def boxes(i, end):
        while i + 8 <= end:
            size, kind = struct.unpack(">I4s", data[i:i + 8])
            head = 8
            if size == 1:
                size, head = struct.unpack(">Q", data[i + 8:i + 16])[0], 16
            elif size == 0:
                size = end - i
            if size < head:
                raise ValueError(f"{path.name}: damaged MP4")
            yield kind, i + head, i + size
            i += size

    secs, dims = None, []

    def walk(i, end):
        nonlocal secs
        for kind, a, b in boxes(i, end):
            if kind in (b"moov", b"trak"):
                walk(a, b)
            elif kind == b"mvhd":
                if data[a] == 1:
                    scale, dur = struct.unpack(">IQ", data[a + 20:a + 32])
                else:
                    scale, dur = struct.unpack(">II", data[a + 12:a + 20])
                secs = dur / scale
            elif kind == b"tkhd":
                w, h = struct.unpack(">II", data[b - 8:b])
                if w and h:
                    dims.append((w >> 16, h >> 16))
    walk(0, len(data))
    if secs is None or not dims:
        raise ValueError(f"{path.name}: no MP4 header found")
    return secs, dims[0][0], dims[0][1]


def load_reel(folder, video, problems):
    """Check a Reel's video and cover; returns (video, cover or None)."""
    try:
        secs, w, h = mp4_info(video)
        print(f"{video.name}: {w}x{h}, {secs:.1f} s, {video.stat().st_size / 1e6:.1f} MB")
        if not 3 <= secs <= 900:
            problems.append(f"{video.name} is {secs:.1f} s long; a Reel is 3 s to 15 min")
        if abs(w / h - 9 / 16) > 0.01:
            print(f"  note: {w}x{h} is not 9:16; Instagram will show it with bars or cropped")
    except ValueError as e:
        problems.append(str(e))
    if video.stat().st_size > 5_000_000:
        problems.append(f"{video.name} is over 5 MB; keep files in this repo under 5 MB (re-encode it)")
    cover = folder / "cover.jpg"
    others = [p.name for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".mp4") and p not in (video, cover)]
    if others:
        problems.append(f"a Reel folder holds one MP4 and at most cover.jpg; also found {', '.join(others)}")
    if cover.exists():
        try:
            cw, ch = jpeg_size(cover)
            if cw > 1440 or cover.stat().st_size > 8_000_000:
                problems.append("cover.jpg must be at most 1440 px wide and 8 MB")
        except ValueError as e:
            problems.append(str(e))
    if (folder / "alt.txt").exists():
        print("  note: alt.txt is ignored; Instagram takes alt text for pictures only")
    return video, cover if cover.exists() else None


def load(folder):
    """The folder's pictures (or Reel), caption and alt texts, or exit naming every problem."""
    problems = []
    videos = sorted(p for p in folder.iterdir() if p.suffix.lower() == ".mp4")
    if len(videos) > 1:
        problems.append(f"{len(videos)} MP4 files; a Reel has one")
    reel = load_reel(folder, videos[0], problems) if len(videos) == 1 else None
    pics = [] if videos else sorted(p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg"))
    if not videos and not 1 <= len(pics) <= 10:
        problems.append(f"{len(pics)} JPEG pictures; Instagram takes 1 to 10")
    shapes = set()
    for p in pics:
        try:
            w, h = jpeg_size(p)
        except ValueError as e:
            problems.append(str(e))
            continue
        shapes.add(round(w / h, 2))
        if not 0.8 - 0.005 <= w / h <= 1.91 + 0.005:
            problems.append(f"{p.name} is {w}x{h}; the shape must be between 4:5 and 1.91:1")
        if not 320 <= w <= 1440:
            problems.append(f"{p.name} is {w} px wide; Instagram takes 320 to 1440")
        if p.stat().st_size > 8_000_000:
            problems.append(f"{p.name} is over 8 MB")
    if len(shapes) > 1:
        problems.append("the pictures have different shapes; Instagram crops a carousel to the first one's")
    cap_file = folder / "caption.txt"
    caption = cap_file.read_text().strip() if cap_file.exists() else ""
    if not caption:
        problems.append("caption.txt is missing or empty")
    if len(caption) > MAX_CAPTION:
        problems.append(f"the caption has {len(caption)} characters; at most {MAX_CAPTION}")
    if len(re.findall(r"(?<!\w)#\w", caption)) > MAX_TAGS:
        problems.append(f"the caption has more than {MAX_TAGS} hashtags")
    if len(re.findall(r"(?<!\w)@\w", caption)) > 20:
        problems.append("the caption has more than 20 @mentions")
    alt_file = folder / "alt.txt"
    alts = alt_file.read_text().strip().splitlines() if alt_file.exists() and not videos else []
    if alts and len(alts) != len(pics):
        problems.append(f"alt.txt has {len(alts)} lines for {len(pics)} pictures")
    if problems:
        sys.exit("Not posted:\n  - " + "\n  - ".join(problems))
    return pics, reel, caption, [a.strip()[:1000] for a in alts] or [""] * len(pics)


def wait_for_url(url, kind, tries=20, pause=15):
    """A new commit can take a moment to reach jsDelivr or raw GitHub; Instagram fetches the file itself."""
    for _ in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, method="HEAD"), timeout=30) as r:
                if r.status == 200 and kind in r.headers.get("Content-Type", ""):
                    return
        except urllib.error.URLError:
            pass
        time.sleep(pause)
    raise ApiError(f"{url} never became reachable as {kind}")


def wait_ready(container, token, host, tries=30):
    for _ in range(tries):  # Meta: images are usually FINISHED at once; allow up to ~5 minutes
        status = call("GET", container, token, host, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise ApiError(f"media container {status}")
        time.sleep(10)
    raise ApiError(f"media container still not ready after {tries * 10 // 60} minutes")


def save_posted(folder, record):
    fd, tmp = tempfile.mkstemp(dir=folder, suffix=".tmp")
    with os.fdopen(fd, "w") as f:
        json.dump(record, f, indent=2)
        f.write("\n")
    os.replace(tmp, folder / "posted.json")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", help="the post's folder, e.g. instagram/2026-11-27-nyd-launch")
    ap.add_argument("--base-url", required=True, help="public address of the repo's files (raw GitHub)")
    ap.add_argument("--video-base-url", help="public address that serves MP4 as video/mp4 (jsDelivr); default --base-url")
    ap.add_argument("--publish", action="store_true", help="post it (otherwise only check)")
    a = ap.parse_args()

    folder = (ROOT / a.folder).resolve()
    if not folder.is_dir() or folder.parent != ROOT / "instagram":
        sys.exit(f"{a.folder}: not a folder directly under instagram/")
    rel = folder.relative_to(ROOT).as_posix()
    if (folder / "posted.json").exists():
        done = json.loads((folder / "posted.json").read_text())
        sys.exit(f"{rel} was already posted: {done.get('permalink', '?')}")

    pics, reel, caption, alts = load(folder)
    what = "a Reel" + (" with a cover" if reel and reel[1] else "") if reel else f"{len(pics)} picture(s)"
    print(f"{rel}: {what}, caption {len(caption)} characters")
    print("  " + caption.replace("\n", "\n  "))

    token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not token:
        print("No IG_ACCESS_TOKEN: checked the folder only.")
        return
    try:
        host, ig_id, user = find_account(token)
        base = a.base_url.rstrip("/") + "/" + urllib.parse.quote(rel)
        urls = [f"{base}/{urllib.parse.quote(p.name)}" for p in pics]
        for u in urls:
            wait_for_image(u)
        if reel:
            vbase = (a.video_base_url or a.base_url).rstrip("/") + "/" + urllib.parse.quote(rel)
            video, cover = reel
            params = {"media_type": "REELS", "video_url": f"{vbase}/{urllib.parse.quote(video.name)}",
                      "caption": caption, "share_to_feed": "true"}
            wait_for_url(params["video_url"], "video/mp4")
            if cover:
                params["cover_url"] = f"{vbase}/cover.jpg"
                wait_for_url(params["cover_url"], "image/jpeg")
            container = call("POST", f"{ig_id}/media", token, host, **params)["id"]
            wait_ready(container, token, host, tries=60)   # video takes Instagram a while to process
            print(f"Instagram fetched the video and built the Reel for @{user}.")
            if not a.publish:
                print("Check only: nothing was posted. Run again with publish ticked to post it.")
                return
        elif len(pics) == 1:
            params = {"image_url": urls[0], "caption": caption}
            if alts[0]:
                params["alt_text"] = alts[0]
            container = call("POST", f"{ig_id}/media", token, host, **params)["id"]
        else:
            children = []
            for u, alt in zip(urls, alts):
                params = {"image_url": u, "is_carousel_item": "true"}
                if alt:
                    params["alt_text"] = alt
                children.append(call("POST", f"{ig_id}/media", token, host, **params)["id"])
            for c in children:
                wait_ready(c, token, host)
            container = call("POST", f"{ig_id}/media", token, host, media_type="CAROUSEL",
                             children=",".join(children), caption=caption)["id"]
        if not reel:
            wait_ready(container, token, host)
            print(f"Instagram fetched every picture and built the post for @{user}.")
            if not a.publish:
                print("Check only: nothing was posted. Run again with publish ticked to post it.")
                return
        media_id = call("POST", f"{ig_id}/media_publish", token, host, creation_id=container)["id"]
        link = call("GET", media_id, token, host, fields="permalink").get("permalink", "")
        save_posted(folder, {"id": media_id, "permalink": link, "account": user,
                             "posted": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")})
        print(f"Posted to @{user}: {link}")
    except ApiError as e:
        sys.exit(f"Not posted: {e}")


if __name__ == "__main__":
    main()
