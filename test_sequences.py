#!/usr/bin/env python3
"""Cross-check temporal decisions on every four-picture word over five hashes."""
from itertools import product
from pathlib import Path
import sys

from test_native import HASHES, Suite


def expected(sequence, threshold, match, maxframes, pair):
    """Consider both lengths independently. The shortest eligible event wins."""
    hashes = [HASHES[c] for c in sequence]

    def distance(i, j):
        return (hashes[i] ^ hashes[j]).bit_count()

    result = {}
    for i in range(1, len(sequence) - 1):
        if distance(i - 1, i) <= threshold:
            continue
        for length in range(1, maxframes + 1):
            after = i + length
            if after >= len(sequence) or distance(i - 1, after) > match:
                continue
            internal = distance(i, after - 1)
            if internal > pair:
                continue
            if length == 1 or internal:
                if distance(after - 1, after) <= threshold:
                    continue
            result[i] = length
            break
    return result


def main():
    exe = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).with_name("ffmpeg-rogue"))
    suite = Suite(exe)
    seq = "".join("".join(row) for row in product(HASHES, repeat=4))
    settings = [
        (16, 8, 2, 0), (16, 8, 1, 0), (16, 8, 2, 2), (16, 8, 2, 3),
        (0, 0, 2, 0), (0, 64, 2, 64), (64, 64, 2, 64), (32, 3, 2, 3),
        (33, 3, 2, 3), (32, 2, 2, 6), (31, 31, 2, 64), (20, 0, 2, 5),
    ]
    for t, m, n, p in settings:
        opts = f"threshold={t}:match={m}:maxframes={n}:pair={p}:log=0"
        suite.synth(opts, seq, expected(seq, t, m, n, p), opts, vfr=True, hashes=True)
    print(f"{len(settings)} configurations, {len(seq)*len(settings)} frames checked")


if __name__ == "__main__":
    main()
