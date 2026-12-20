#!/usr/bin/env python3
"""Regression tests for the native FFmpeg roguedetect filter.

Requires Python 3.10+ and a build with roguedetect. No third-party imports.
Run python3 test_native.py --ffmpeg ./ffmpeg-rogue --fixtures ./fixtures
Omit --fixtures to run only the generated, in-memory cases.
"""

import argparse
import random
import re
import subprocess
import sys
from pathlib import Path


PREFIX = "lavfi.roguedetect."
EVENT_KEYS = {"length", "start", "in", "out", "return"}
HEADER = re.compile(r"frame:\s*(\d+)\s+pts:\s*(-?\d+)\s+pts_time:")
RAW = ["-f", "rawvideo", "-pixel_format", "gray", "-video_size", "64x64",
       "-framerate", "30", "-i", "pipe:0"]
VFR = "setpts=41+N+floor(N/2)"
# Each 2x2 block has identical samples, so area resizing is exact. The expected
# 64-bit values use a direct, orthonormal 32x32 DCT, zero DC, mean threshold,
# and LSB-first packing per row. The nearest decision boundary is > 0.1 away.
HASHES = {"A": 0xccec6a334eb6890f, "B": 0x0964353bb97786f3,
          "C": 0xf9517c7e1243cbb5, "a": 0x4dec4a334eb6890f, "Z": 0}


def make_pattern(seed, alter=0):
    rng = random.Random(seed)
    values = bytearray(rng.randrange(256) for _ in range(1024))
    for i in range(alter):
        values[i] ^= 255
    return b"".join(b"".join(bytes([v, v]) for v in values[i:i+32]) * 2
                    for i in range(0, 1024, 32))


PATTERNS = {"A": make_pattern(0), "B": make_pattern(1), "C": make_pattern(2),
            "a": make_pattern(0, 4), "Z": bytes(4096)}


def raw(symbols):
    return b"".join(PATTERNS[c] for c in symbols)


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def parse(text):
    frames = []
    for line in text.splitlines():
        m = HEADER.match(line)
        if m:
            require(int(m[1]) == len(frames), f"Out of sequence metadata: {line}")
            frames.append((int(m[2]), {}))
        elif line.startswith(PREFIX):
            key, value = line[len(PREFIX):].split("=", 1)
            frames[-1][1][key] = value
    return frames


class Suite:
    def __init__(self, exe):
        self.exe = exe
        self.count = 0

    def run(self, source, graph, data=None, checksums=False):
        cmd = [self.exe, "-nostdin", "-hide_banner", "-v", "error", *source,
               "-map", "0:v:0", "-an", "-vf", graph]
        cmd += ["-fps_mode", "passthrough", "-f", "framehash", "-"] if checksums else ["-f", "null", "-"]
        p = subprocess.run(cmd, input=data, stdout=subprocess.PIPE,
                           stderr=subprocess.PIPE, timeout=45)
        require(p.returncode == 0, f"FFmpeg returned {p.returncode} on {graph}: "
                + p.stderr.decode(errors="replace"))
        return p.stdout.decode()

    def passed(self, name):
        self.count += 1
        print(f"PASS {self.count:02}  {name}", flush=True)

    def inspect(self, name, source, expected, count, opts="", data=None,
                symbols=None, vfr=False, hashes=False):
        options = [s for s in [opts, "hash=1" if hashes else ""] if s]
        rd = "roguedetect" + ("=" + ":".join(options) if options else "")
        # Mark every input, including the frames with no event or hash.
        graph = ("metadata=add:key=check.input:value=1," + rd + ",metadata=print:file=-")
        if vfr:
            graph = VFR + "," + graph
        frames = parse(self.run(source, graph, data))
        require(len(frames) == count, f"{name}: expected {count} frames, got {len(frames)}")
        actual = {}
        for i, (pts, tags) in enumerate(frames):
            desc = f"{name} frame {i}"
            if symbols:
                target = 41 + i + i//2 if vfr else i
                require(pts == target, f"{desc}: expected pts {target}, got {pts}")
            require(("hash" in tags) == hashes, f"{desc}: incorrect hash option {tags}")
            if hashes and symbols:
                require(int(tags["hash"], 16) == HASHES[symbols[i]],
                        f"{desc}: unexpected pHash {tags['hash']}")
            if EVENT_KEYS.intersection(tags):
                require(EVENT_KEYS.issubset(tags), f"{desc}: partial event {tags}")
                size = int(tags["length"])
                require(size in (1, 2) and 0 < i < count-size, f"{desc}: unbounded event {tags}")
                require(int(tags["start"]) == i, f"{desc}: start metadata {tags}")
                actual[i] = size
                if symbols:
                    def distance(a, b):
                        return (HASHES[symbols[a]] ^ HASHES[symbols[b]]).bit_count()
                    for key, a, b in [("in", i-1, i), ("out", i+size-1, i+size),
                                      ("return", i-1, i+size)]:
                        require(int(tags[key]) == distance(a, b),
                                f"{desc}: incorrect {key} distance {tags}")
        require(actual == expected, f"{name}: expected {expected}, got {actual}")
        self.passed(name)

    def synth(self, name, sequence, expected, opts="", **kwargs):
        self.inspect(name, RAW, expected, len(sequence), opts, raw(sequence),
                     sequence, **kwargs)

    def verify_hashes(self, name, source, data=None, vfr=False):
        stage = VFR if vfr else "null"
        plain = self.run(source, stage, data, True)
        marked = self.run(source, stage + ",roguedetect=hash=1", data, True)
        require(plain == marked, name + ": decoded data, duration, time base or PTS changed")
        entries = [s.split(",") for s in marked.splitlines() if s and not s.startswith("#")]
        require(entries, name + ": no frame hashes")
        if data is not None:
            require(len(entries) == len(data)//4096, name + ": missing frames")
        if vfr:
            require([int(row[2]) for row in entries] ==
                    [41+i+i//2 for i in range(len(entries))], name + ": VFR test input changed")
        self.passed(f"{name} ({len(entries)} frames)")

    def generated(self):
        self.synth("one-frame input", "A", {}, hashes=True)
        self.synth("two-frame input", "AB", {}, hashes=True)
        self.synth("flat black", "ZZZZZ", {}, hashes=True)
        self.synth("unchanged picture", "AAAAAAA", {})
        self.synth("normal cut", "AAABBB", {})
        self.synth("unrelated neighbors", "AABCC", {})
        self.synth("single at EOF", "ABA", {1: 1}, hashes=True)
        self.synth("double at EOF", "ABBA", {1: 2}, hashes=True)
        self.synth("one-frame detector", "AABAA", {2: 1}, "maxframes=1")
        self.synth("two-frame detection disabled", "AABBAA", {}, "maxframes=1")
        self.synth("long insert excluded", "AABBBAA", {})
        self.synth("two unrelated inserts excluded", "AABCAA", {})
        self.synth("threshold is strict", "AABAA", {}, "threshold=33")
        self.synth("threshold below measured distance", "AABAA", {2: 1}, "threshold=32")
        self.synth("return exceeds limit", "AABaa", {}, "match=2")
        self.synth("return equals limit", "AABaa", {2: 1}, "match=3")
        self.synth("default requires identical pair", "BBAaBB", {})
        self.synth("pair tolerance below distance", "BBAaBB", {}, "pair=2")
        self.synth("pair tolerance equals distance", "BBAaBB", {2: 2}, "pair=3", hashes=True)
        sequence = "AABAAACCAA"
        self.synth("event placement with nonzero variable PTS", sequence,
                   {2: 1, 6: 2}, vfr=True, hashes=True)
        self.verify_hashes("VFR pixel and timestamp integrity", RAW, raw(sequence), True)

    def fixtures(self, folder):
        delivery = ["-i", str(folder / "delivery.mp4")]
        clean = ["-i", str(folder / "redelivery.mp4")]
        default = {45: 1, 135: 1, 225: 1, 315: 1}
        self.inspect("delivery (strict defaults)", delivery, default, 360)
        self.inspect("delivery (near pair)", delivery, {**default, 180: 2}, 360, "pair=6")
        self.inspect("clean re-encode (intentional flash only)", clean, {45: 1}, 360)
        self.verify_hashes("delivery pixel and timestamp integrity", delivery)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--ffmpeg", default="ffmpeg", help="Native FFmpeg executable")
    parser.add_argument("--fixtures", type=Path, help="Optional folder with delivery.mp4 and redelivery.mp4")
    args = parser.parse_args()
    suite = Suite(args.ffmpeg)
    suite.generated()
    if args.fixtures is not None:
        suite.fixtures(args.fixtures)
    print(f"{suite.count} checks passed")


if __name__ == "__main__":
    try:
        main()
    except (AssertionError, OSError, ValueError, subprocess.SubprocessError) as exc:
        sys.exit(f"FAIL {exc}")
