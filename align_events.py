#!/usr/bin/env python3
"""Look up RogueDetect events in a FrameAlign map without filling any gaps."""
import argparse
import json
from pathlib import Path
import re

PREFIX = "lavfi.roguedetect."
SIDES = ("left", "right")


def read_events(text):
    # After metadata=select the printer renumbers its frames. A header only
    # separates records. The detector's start tag retains the source index.
    fields = None
    for line in [*text.splitlines(), "frame:"]:
        line = line.strip()
        if line.startswith("frame:"):
            if fields is not None:
                if set(fields) != {"start", "length"} or fields["length"] not in (1, 2):
                    raise ValueError("Expected start and length (1 or 2) in every details.txt record")
                yield fields["start"], fields["length"]
            fields = {}
        elif line:
            if fields is None:
                raise ValueError("Expected FFmpeg metadata frame header")
            name, _, value = line.partition("=")
            if name not in (PREFIX + "start", PREFIX + "length"):
                continue
            key = name.removeprefix(PREFIX)
            if key in fields or not re.fullmatch("[0-9]+", value):
                raise ValueError(f"Duplicate or invalid {name}")
            fields[key] = int(value)


def frame_index(report, side):
    if not isinstance(report, dict) or report.get("format") != "framealign/1":
        raise ValueError("Expected a framealign/1 report")
    if side not in SIDES:
        raise ValueError("Choose the side scanned by RogueDetect")
    counts = {s: report.get(s + "_count") for s in SIDES}
    if any(type(n) is not int or n < 0 for n in counts.values()):
        raise ValueError("Invalid input frame counts")
    seen = {s: set() for s in SIDES}
    lookup = {}

    def register(s, i):
        if type(i) is not int or not 0 <= i < counts[s] or i in seen[s]:
            raise ValueError(f"Invalid or duplicate {s} frame {i}")
        seen[s].add(i)

    pairs = report.get("pairs")
    if (not isinstance(pairs, list) or type(report.get("matched_count")) is not int
            or len(pairs) != report["matched_count"]):
        raise ValueError("Invalid pair count")
    for row in pairs:
        if not isinstance(row, list) or len(row) != 3 or type(row[2]) is not int or not 0 <= row[2] <= 64:
            raise ValueError("Invalid FrameAlign pair")
        left, right, distance = row
        register("left", left)
        register("right", right)
        lookup[left if side == "left" else right] = dict(left=left, right=right, distance=distance, gap=None)
    for s in SIDES:
        gaps = report.get(s + "_gaps")
        if not isinstance(gaps, list):
            raise ValueError(f"Missing {s} gaps")
        for row in gaps:
            if not isinstance(row, list) or len(row) != 2 or not isinstance(row[1], str) or not row[1]:
                raise ValueError(f"Invalid {s} gap")
            index, reason = row
            register(s, index)
            if side == s:
                frame = dict(left=None, right=None, distance=None, gap=reason)
                frame[side] = index
                lookup[index] = frame
        if len(seen[s]) != counts[s]:
            raise ValueError(f"Incomplete map for {s} input")
    return lookup


def align_events(text, report, side):
    lookup = frame_index(report, side)
    events = []
    for start, length in read_events(text):
        if start + length > len(lookup):
            raise ValueError(f"Event at {start} extends beyond the {side} input")
        frames = [lookup[i] for i in range(start, start + length)]
        events.append(dict(start=start, length=length, frames=frames))
    return dict(side=side, events=events)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("details", type=Path, help="FFmpeg metadata output with start and length")
    parser.add_argument("report", type=Path, help="FrameAlign JSON report")
    parser.add_argument("--side", choices=SIDES, required=True, help="Input scanned by RogueDetect")
    args = parser.parse_args()
    try:
        report = json.loads(args.report.read_text(encoding="utf-8"))
        result = align_events(args.details.read_text(encoding="utf-8"), report, args.side)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
