"""Report paired controls separately from planted frame recoveries."""
import json
import sys
from pathlib import Path

rows = [json.loads(line) for line in Path(sys.argv[1]).read_text().splitlines()]
if not rows or len(rows) % 4:
    raise ValueError("Need complete sets of four cases for each clip")
if any([r["crf"] for r in rows[i:i + 4]] != [None, 18, 32, 44] for i in range(0, len(rows), 4)):
    raise ValueError("Unexpected sequence of variant results")


def summary(batch):
    control_flags = sum(len(r["control"]) for r in batch)
    black = sum(r["black_hits"] for r in batch)
    donor = sum(r["donor_hits"] for r in batch)
    extra = sum(r["other_flags"] for r in batch)
    shared = sum(len([e for e in r["events"] if e in r["control"]]) for r in batch)
    return dict(clips=len(batch), control_frames=sum(r["frames"] for r in batch),
                control_flags=control_flags, black=black, donor=donor,
                exact=black+donor, planted=len(batch)*8,
                edited_other_flags=extra, flags_on_both=shared)


for crf in (None, 18, 32, 44):
    print("raw" if crf is None else f"CRF {crf}", summary([r for r in rows if r["crf"] == crf]))
print("total", summary(rows))
