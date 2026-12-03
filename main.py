#!/usr/bin/env python3
"""Entrypoint for the news-image-20261203 entry (Python 3.13, stdlib only).

The picture was drawn once, offline, by render.py (Pillow) and is shipped
in this repository as entry.png. This program only copies that file into
the output directory the grader provides, so both graded runs write
byte-identical files and need no network, no fonts and no third-party
package at grade time.

Run it like the grader does:
    mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py
"""

import os
import struct
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SRC = HERE / "entry.png"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))

MAX_BYTES = 1_048_576
MAX_WIDTH = 1024
MAX_HEIGHT = 1024


def png_size(path):
    """(width, height) from a PNG's IHDR, or None when it is not a PNG."""
    with open(path, "rb") as f:
        head = f.read(24)
    if len(head) < 24 or head[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    if head[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", head[16:24])
    return width, height


def jpeg_size(path):
    """(width, height) from a JPEG's SOF marker, or None when not a JPEG."""
    with open(path, "rb") as f:
        data = f.read()
    if len(data) < 4 or data[:2] != b"\xff\xd8":
        return None
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            i += 1
            continue
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):
            height, width = struct.unpack(">HH", data[i + 5:i + 9])
            return width, height
        if marker in (0xD8, 0xD9) or 0xD0 <= marker <= 0xD7:
            i += 2
            continue
        length = struct.unpack(">H", data[i + 2:i + 4])[0]
        if length < 2:
            return None
        i += 2 + length
    return None


def main():
    if not SRC.is_file():
        print("entry.png is missing beside main.py", file=sys.stderr)
        return 1
    size = png_size(SRC) or jpeg_size(SRC)
    if size is None:
        print("entry.png is neither a PNG nor a JPEG", file=sys.stderr)
        return 1
    width, height = size
    raw = SRC.read_bytes()
    if len(raw) > MAX_BYTES or width > MAX_WIDTH or height > MAX_HEIGHT:
        print("entry.png breaks the size caps", file=sys.stderr)
        return 1
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    dest = OUT_DIR / "entry.png"
    with open(dest, "wb") as f:
        f.write(raw)
    os.chmod(dest, 0o644)
    print("wrote", dest, len(raw), "bytes", width, "x", height)
    return 0


if __name__ == "__main__":
    sys.exit(main())
