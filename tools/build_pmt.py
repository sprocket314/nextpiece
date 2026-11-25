#!/usr/bin/env python3
"""Copy the PMT guide ("How a math trade works") into the blog, with its fonts self-hosted.

    python3 tools/build_pmt.py [path/to/puzzle_math_trade]

The guide's source of truth is docs/how-math-trades-work.html in the PMT repo
(~/claude/puzzle_math_trade). This writes:

- assets/pmt/guide.html   the guide's <style> and body, without its head tags
- assets/pmt/fonts.css    @font-face rules pointing at the copies below
- static/pmt/fonts/*.woff2  the guide's fonts (latin and latin-ext only), downloaded once from
                            Google Fonts so visitors never load anything from Google

layouts/pmt/single.html wraps them into the standalone page at /pmt/. Run this after every
change to the guide, then preview and commit. The fonts are under the SIL Open Font License 1.1
(static/pmt/fonts/FONTS.md).
"""
import os
import re
import sys
import tempfile
import urllib.request
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "claude/puzzle_math_trade")
GUIDE = SRC / "docs/how-math-trades-work.html"
ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets/pmt"
FONTS = ROOT / "static/pmt/fonts"
SUBSETS = {"latin", "latin-ext"}
# Google serves woff2 only to browsers it recognises; a generic modern browser string is enough.
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0 Safari/537.36"


def write(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, suffix=".tmp")
    with os.fdopen(fd, "wb") as f:
        f.write(data)
    os.replace(tmp, path)
    print(f"wrote {path.relative_to(ROOT)}  {len(data) / 1e3:.1f} KB")


def fetch(url: str) -> bytes:
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=30) as r:
        return r.read()


g = GUIDE.read_text(encoding="utf-8")
m = re.search(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/[^"]+)">', g)
assert m, "the guide no longer links its Google Fonts stylesheet"
css_url = m.group(1).replace("&amp;", "&")
start = g.index("<style>")  # everything before it is head material: title, metas, font links
body = g[start:]
assert "<main" in body and "</main>" in body, "the guide's <main> is missing"
write(ASSETS / "guide.html", (body.rstrip() + "\n").encode())

# --- fonts: keep the latin subsets, download each file, point the rules at the local copies ---
css = fetch(css_url).decode()
blocks = re.findall(r"/\*\s*([\w-]+)\s*\*/\s*(@font-face\s*\{[^}]*\})", css)
assert blocks, "no @font-face rules came back from Google Fonts"
rules, keep = [], set()
for subset, rule in blocks:
    if subset not in SUBSETS:
        continue
    family = re.search(r"font-family:\s*'([^']+)'", rule).group(1)
    weight = re.search(r"font-weight:\s*([\d ]+);", rule).group(1).strip().replace(" ", "-")
    style = re.search(r"font-style:\s*(\w+);", rule).group(1)
    url = re.search(r"url\((https://[^)]+\.woff2)\)", rule).group(1)
    name = f"{family.lower().replace(' ', '-')}-{weight}-{style}-{subset}.woff2"
    write(FONTS / name, fetch(url))
    keep.add(name)
    rules.append(f"/* {family} {weight} {style}, {subset} */\n" + rule.replace(url, f"fonts/{name}"))
for old in FONTS.glob("*.woff2"):  # drop fonts the guide no longer uses
    if old.name not in keep:
        old.unlink()
        print(f"removed {old.relative_to(ROOT)}")
write(ASSETS / "fonts.css", ("\n".join(rules) + "\n").encode())
stale = ASSETS / "fonts.url"
if stale.exists():
    stale.unlink()
    print(f"removed {stale.relative_to(ROOT)}")
