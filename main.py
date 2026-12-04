#!/usr/bin/env python3
"""Entrypoint: copy entry.png to $MAKEFUN_OUTPUT_DIR/entry.png."""
import hashlib
import os
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024


def main():
    here = Path(__file__).resolve().parent
    source = here / "entry.png"
    if not source.is_file():
        print("error: entry.png not found next to main.py", file=sys.stderr)
        return 1
    data = source.read_bytes()
    if len(data) > MAX_BYTES:
        print(f"error: entry.png is {len(data)} bytes, over 1 MiB", file=sys.stderr)
        return 1
    if not data.startswith(PNG_SIGNATURE):
        print("error: entry.png does not start with the PNG signature", file=sys.stderr)
        return 1
    if len(data) < 33 or data[12:16] != b"IHDR":
        print("error: entry.png has no PNG IHDR chunk", file=sys.stderr)
        return 1
    width, height = struct.unpack(">II", data[16:24])
    if (width, height) != (1024, 1024):
        print(f"error: entry.png is {width}x{height}, expected 1024x1024", file=sys.stderr)
        return 1

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "entry.png"
    out_path.write_bytes(data)

    written = out_path.read_bytes()
    if hashlib.sha256(written).hexdigest() != hashlib.sha256(data).hexdigest():
        print("error: written file does not match source sha256", file=sys.stderr)
        return 1
    print(f"output: {out_path}")
    print(f"bytes: {len(written)}")
    print(f"sha256: {hashlib.sha256(written).hexdigest()}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
