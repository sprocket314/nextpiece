#!/usr/bin/env python3
"""Copy the PMT guide ("How a math trade works") into the blog.

    python3 tools/build_pmt.py [path/to/puzzle_math_trade]

The guide's source of truth is docs/how-math-trades-work.html in the PMT repo
(~/claude/puzzle_math_trade). This writes:

- assets/pmt/guide.html  the guide's <style> and body, without its head tags
- assets/pmt/fonts.url   the guide's Google Fonts stylesheet, linked from the page head

layouts/pmt/single.html wraps them into the standalone page at /pmt/. Run this after every
change to the guide, then preview and commit.
"""
import os
import re
import sys
import tempfile
from pathlib import Path

SRC = Path(sys.argv[1] if len(sys.argv) > 1 else Path.home() / "claude/puzzle_math_trade")
GUIDE = SRC / "docs/how-math-trades-work.html"
DST = Path(__file__).resolve().parent.parent / "assets/pmt"


def write(name: str, text: str) -> None:
    DST.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=DST, suffix=".tmp")
    with os.fdopen(fd, "w", encoding="utf-8") as f:
        f.write(text)
    os.replace(tmp, DST / name)
    print(f"wrote {DST / name}  {len(text.encode()) / 1e3:.1f} KB")


g = GUIDE.read_text(encoding="utf-8")
fonts = re.search(r'<link rel="stylesheet" href="(https://fonts\.googleapis\.com/[^"]+)">', g)
assert fonts, "the guide no longer links its Google Fonts stylesheet"
start = g.index("<style>")  # everything before it is head material: title, metas, font links
body = g[start:]
assert "<main" in body and "</main>" in body, "the guide's <main> is missing"
write("guide.html", body.rstrip() + "\n")
write("fonts.url", fonts.group(1) + "\n")
