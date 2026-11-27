#!/usr/bin/env python3
"""Deliver the finished 27 November 2026 poster to the grader.

The picture itself was drawn ahead of time by draw_poster.py, which
needs Pillow, and the grading sandbox ships nothing but the standard
library. So this entrypoint does no drawing at all: it checks the
picture that ships beside it and places an exact copy where the
grader asked for it, the same bytes on every run.

What it checks before copying:
  * the file starts with the eight PNG signature bytes;
  * its IHDR chunk says 1024 by 1024, matching the bounty cap;
  * it is no bigger than 1 MiB (1048576 bytes).

Run: MAKEFUN_OUTPUT_DIR=out python3 main.py
"""

import os
import struct
from pathlib import Path

POSTER = "entry.png"
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1048576
MAX_SIDE = 1024


def shipped_poster():
    """The poster file shipped beside this script."""
    return Path(__file__).resolve().parent / POSTER


def destination():
    """The folder the grader asks for, falling back to /output."""
    return Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")


def read_dimensions(blob):
    """Width and height from the PNG IHDR chunk, or None if unreadable."""
    if len(blob) < 33 or blob[:8] != PNG_SIGNATURE:
        return None
    if blob[12:16] != b"IHDR":
        return None
    width, height = struct.unpack(">II", blob[16:24])
    return width, height


def verify_poster(blob):
    """Raise ValueError unless the shipped bytes are a legal entry."""
    if len(blob) > MAX_BYTES:
        raise ValueError("poster is over the 1 MiB cap")
    dims = read_dimensions(blob)
    if dims is None:
        raise ValueError("poster is not a PNG with an IHDR chunk")
    width, height = dims
    if width > MAX_SIDE or height > MAX_SIDE:
        raise ValueError("poster is larger than 1024 by 1024")


def main():
    """Verify the poster, then copy it into the destination folder."""
    blob = shipped_poster().read_bytes()
    verify_poster(blob)
    out = destination()
    out.mkdir(parents=True, exist_ok=True)
    (out / POSTER).write_bytes(blob)


if __name__ == "__main__":
    main()
