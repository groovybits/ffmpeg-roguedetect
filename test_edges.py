#!/usr/bin/env python3
"""Check metadata isolation and unused sample bits with a native FFmpeg build."""

import random
import struct
import subprocess
import sys
from pathlib import Path

EXE = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).with_name("ffmpeg-rogue"))
PREFIX = "lavfi.roguedetect."


def tags(fmt, frames, graph):
    cmd = [EXE, "-nostdin", "-v", "error", "-noauto_conversion_filters",
           "-f", "rawvideo", "-s", "96x96", "-pix_fmt", fmt, "-i", "pipe:0",
           "-vf", graph + ",metadata=print:file=-", "-f", "null", "-"]
    data = subprocess.check_output(cmd, input=frames, timeout=30).decode()
    rows = []
    for line in data.splitlines():
        if line.startswith("frame:"):
            rows.append({})
        elif "=" in line:
            key, value = line.split("=", 1)
            rows[-1][key] = value
    return rows


def main():
    rng = random.Random(1)
    a, b = rng.randbytes(96 * 96), rng.randbytes(96 * 96)
    frames = a + b + b + a
    first = "metadata=add:key=check.original:value=kept,roguedetect=hash=1"
    records = tags("gray", frames, first)
    if len(records) != 4 or records[1].get(PREFIX + "length") != "2":
        raise SystemExit("Expected a paired interruption from the first detector")
    second = first + ",roguedetect=threshold=64"
    if tags("gray", frames, second) != [{"check.original": "kept"}] * 4:
        raise SystemExit("Stale detection tags or unrelated metadata lost")
    print("PASS repeated filters replace only their own results")

    reference = records[0][PREFIX + "hash"]
    for depth in (10, 12):
        clean = [x << (depth - 8) for x in a]
        dirty = [x | (1 << depth) for x in clean]
        packed = struct.pack("=" + str(len(a) * 2) + "H", *clean, *dirty)
        fmt = "gray" + str(depth) + ("le" if sys.byteorder == "little" else "be")
        rows = tags(fmt, packed, "roguedetect=hash=1")
        if [row.get(PREFIX + "hash") for row in rows] != [reference, reference]:
            raise SystemExit("Unused padding changed the hash for " + fmt)
        print("PASS ignored padding in", fmt)


if __name__ == "__main__":
    main()
