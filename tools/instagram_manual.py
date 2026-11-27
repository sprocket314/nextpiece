#!/usr/bin/env python3
"""Post a picture or a carousel to Instagram that is not a blog post, e.g. a product launch.

Run by .github/workflows/instagram-manual.yml (Actions tab > Post to Instagram > Run workflow):

    python3 tools/instagram_manual.py instagram/<folder> --base-url URL [--publish]

A post is a folder under instagram/ holding:
  - its pictures: JPEG, posted in file-name order (01.jpg, 02.jpg, ...), 1 to 10 of them, all
    the same shape, between 4:5 and 1.91:1, 320 to 1440 px wide (tools/instagram_slides.py
    makes them)
  - caption.txt: posted as written (at most 2200 characters, 30 hashtags, 20 @mentions)
  - alt.txt (optional): one line per picture, read out by screen readers

Without --publish it only checks: Instagram fetches every picture and builds the post, but
nothing appears on the account. With --publish it posts, then writes posted.json in the folder
(permalink, id, time); a folder with posted.json is never posted again.

--base-url is where Instagram can fetch the folder's files from: the workflow passes the raw
GitHub address of the commit it runs on. Uses the same token and account as the blog's posts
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
import urllib.parse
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


def load(folder):
    """The folder's pictures, caption and alt texts, or exit naming every problem."""
    problems = []
    pics = sorted(p for p in folder.iterdir() if p.suffix.lower() in (".jpg", ".jpeg"))
    if not 1 <= len(pics) <= 10:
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
    alts = alt_file.read_text().strip().splitlines() if alt_file.exists() else []
    if alts and len(alts) != len(pics):
        problems.append(f"alt.txt has {len(alts)} lines for {len(pics)} pictures")
    if problems:
        sys.exit("Not posted:\n  - " + "\n  - ".join(problems))
    return pics, caption, [a.strip()[:1000] for a in alts] or [""] * len(pics)


def wait_ready(container, token, host):
    for _ in range(30):  # Meta: images are usually FINISHED at once; allow up to ~5 minutes
        status = call("GET", container, token, host, fields="status_code").get("status_code")
        if status == "FINISHED":
            return
        if status in ("ERROR", "EXPIRED"):
            raise ApiError(f"media container {status}")
        time.sleep(10)
    raise ApiError("media container still not ready after 5 minutes")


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
    ap.add_argument("--publish", action="store_true", help="post it (otherwise only check)")
    a = ap.parse_args()

    folder = (ROOT / a.folder).resolve()
    if not folder.is_dir() or folder.parent != ROOT / "instagram":
        sys.exit(f"{a.folder}: not a folder directly under instagram/")
    rel = folder.relative_to(ROOT).as_posix()
    if (folder / "posted.json").exists():
        done = json.loads((folder / "posted.json").read_text())
        sys.exit(f"{rel} was already posted: {done.get('permalink', '?')}")

    pics, caption, alts = load(folder)
    print(f"{rel}: {len(pics)} picture(s), caption {len(caption)} characters")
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
        if len(pics) == 1:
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
