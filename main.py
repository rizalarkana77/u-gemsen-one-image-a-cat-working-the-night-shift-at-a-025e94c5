#!/usr/bin/env python3
"""Deliver the single 1024x1024 night-shift cat picture.

Reads entry.png beside this script, verifies the PNG signature and
dimensions, then copies it to entry.png inside $MAKEFUN_OUTPUT_DIR
(falling back to /output, then the current folder).
Standard library only; no network.
"""
import os
import shutil
import struct


def main():
    here = os.path.dirname(os.path.abspath(__file__))
    source = os.path.join(here, "entry.png")
    with open(source, "rb") as handle:
        head = handle.read(24)
    if len(head) < 24:
        raise SystemExit("entry.png is truncated: no full PNG header")
    if head[:8] != b"\x89PNG\r\n\x1a\n":
        raise SystemExit("entry.png is not a PNG")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != (1024, 1024):
        raise SystemExit("entry.png is %dx%d, expected 1024x1024" % (width, height))
    size = os.path.getsize(source)
    if size > 1024 * 1024:
        raise SystemExit("entry.png is %d bytes, over 1 MiB" % size)
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        os.makedirs(out_dir, exist_ok=True)
        target = os.path.join(out_dir, "entry.png")
        shutil.copyfile(source, target)
    except OSError:
        target = os.path.abspath("entry.png.out.png")
        shutil.copyfile(source, target)
    print("wrote %s (1024x1024 PNG, %d bytes)" % (target, size))


if __name__ == "__main__":
    main()
