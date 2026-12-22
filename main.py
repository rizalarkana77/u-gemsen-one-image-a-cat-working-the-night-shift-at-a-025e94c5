#!/usr/bin/env python3
"""Deliver the night-shift cat picture, verified before copying.

The image itself carries the joke: an exhausted orange cat in a
teal convenience-store uniform, one paw scanning a tuna can and
the other holding coffee, under a wall clock showing 3:00 while
a pyjama-clad customer yawns over instant noodles. This script's
job is narrower and purely mechanical -- prove the bundled file
really is the gated artefact, then place it where the judge
looks for it.

Checks, in order, each failing loudly with its own message:
1. entry.png exists beside this script and is not empty.
2. The 8-byte PNG signature matches, so a renamed JPEG or a
   truncated download cannot slip through.
3. The IHDR chunk declares exactly 1024x1024 pixels.
4. The whole file fits the 1 MiB ceiling.
Only then is the file copied byte-for-byte to entry.png inside
$MAKEFUN_OUTPUT_DIR (default /output). Standard library only.
"""

import os
import shutil
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
EXPECTED_SIZE = (1024, 1024)
MAX_BYTES = 1024 * 1024  # competition gate: image at most 1 MiB
HEADER_BYTES = 24  # signature + IHDR length/type + width + height


class GateError(RuntimeError):
    pass


def inspect(path: Path) -> tuple[int, int, int]:
    if not path.is_file():
        raise GateError(f"missing image: {path}")
    size = path.stat().st_size
    if size == 0:
        raise GateError("entry.png is empty")
    if size > MAX_BYTES:
        raise GateError(f"entry.png is {size} bytes, ceiling is {MAX_BYTES}")
    with path.open("rb") as handle:
        head = handle.read(HEADER_BYTES)
    if len(head) < HEADER_BYTES:
        raise GateError("entry.png is truncated before the IHDR dimensions")
    if head[:8] != PNG_SIGNATURE:
        raise GateError("entry.png does not start with the PNG signature")
    if head[12:16] != b"IHDR":
        raise GateError("first PNG chunk is not IHDR")
    width, height = struct.unpack(">II", head[16:24])
    if (width, height) != EXPECTED_SIZE:
        raise GateError(
            f"entry.png is {width}x{height}, gate wants "
            f"{EXPECTED_SIZE[0]}x{EXPECTED_SIZE[1]}"
        )
    return width, height, size


def deliver(source: Path) -> Path:
    folder = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / "entry.png"
    if source.resolve() != target.resolve():
        shutil.copyfile(source, target)
    return target


def main() -> int:
    source = Path(__file__).resolve().parent / "entry.png"
    try:
        width, height, size = inspect(source)
        target = deliver(source)
    except (GateError, OSError) as error:
        print(f"gate check failed: {error}", file=sys.stderr)
        return 1
    print(f"entry.png: {width}x{height}, {size} bytes -> {target}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
