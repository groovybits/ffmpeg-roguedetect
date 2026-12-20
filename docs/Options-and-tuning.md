# Options and tuning

Start with the defaults and change one setting at a time. Keep a known glitch, a normal cut and a deliberate flash in the test material so you can measure both missed events and false alarms.

## Option reference

A Hamming distance counts how many of the 64 hash bits differ. Zero means identical hashes. Distinct pictures can share a hash.

| Option | Default | Range | Effect |
|---|---:|---:|---|
| `threshold` | 16 | 0–64 | A large change must **exceed** this value. Raising it rejects weaker changes. |
| `match` | 8 | 0–64 | The surrounding pictures may differ by **at most** this many bits. Lowering it requires a closer return. |
| `maxframes` | 2 | 1–2 | Set to 1 to check only single pictures and reduce lookahead to one frame. |
| `pair` | 0 | 0–64 | Maximum distance between the two suspect pictures. Zero requires identical hashes. |
| `hash` | 0 | 0–1 | Write a 16-digit hexadecimal fingerprint on every frame. |
| `log` | 1 | 0–1 | Write one informational log line per event. Setting it to 0 leaves metadata enabled. |

## How the decision works

1. The change from the preceding picture into the candidate must exceed `threshold`.
2. A single frame qualifies if the next change also exceeds `threshold` and the two outer pictures are within `match`.
3. If the single-frame rule fails and `maxframes=2`, the detector tests the pair. The two suspect hashes must fall within `pair`, and the pictures surrounding the pair must fall within `match`. When the suspect hashes differ, the exit change must also exceed `threshold`. Identical suspect hashes follow the original entry-and-return rule.

## Find the smallest useful pair tolerance

```sh
for p in 0 2 3 6; do
  echo "pair=$p"
  ./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
    -an -vf "roguedetect=pair=$p" -f null - 2>&1 |
    sed -n 's/^.*] start=/start=/p'
done
```

The two inserted pictures at frames 180 and 181 differ by three bits. Values 0 and 2 miss them. Values 3 and 6 detect them. Use the lowest tolerance that works across representative clips.

If fast motion produces spurious events, tighten `match` first. Large values can admit unrelated shots. Color shifts, small damaged regions and flat pictures can evade the grayscale fingerprint regardless of tuning.

---

[Guide home](Home.md) · [Usage](Usage.md) · [Metadata and reports](Metadata-and-reports.md)
