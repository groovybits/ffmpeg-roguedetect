# Options and tuning

The filter compares 64-bit fingerprints. The number of differing bits is the Hamming distance. Two different pictures can have the same fingerprint.

## Which frames are compared

For an interruption with two suspect frames, `pair` compares those two frames with each other. The `match` setting compares the frame just before the pair with the one just after it. A single-frame event uses the same return check and skips the pair check.

| Option | Default | Range | Effect |
|---|---:|---:|---|
| `threshold` | 16 | 0–64 | Entry must exceed this many bits. The same rule applies to the exit for a single frame or a pair with different hashes. |
| `match` | 8 | 0–64 | Largest allowed distance between the two surrounding frames. |
| `maxframes` | 2 | 1–2 | Longest event to consider. Setting 1 reduces lookahead to one frame. |
| `pair` | 0 | 0–64 | Largest allowed distance within a pair. Zero requires identical hashes. |
| `hash` | 0 | 0–1 | Write a 16-digit hexadecimal fingerprint on each frame. |
| `log` | 1 | 0–1 | Write one informational line per event. Disabling logging leaves the metadata enabled. |

The detector tries a single frame first. If that fails and `maxframes=2`, it checks the pair. Two identical interior hashes require a large entry change and a close return. The exit distance is recorded even when it is excluded from the decision. See [How it works](How-it-works.md) for the exact comparisons.

## The two samples use different settings

| Sample | Frames | Distance within pair | Return distance | Smallest change from defaults that detects the pair |
|---|---:|---:|---:|---|
| `fixtures/delivery.mp4` | 180–181 | 3 | 4 | `pair=3` |
| Separate `rogue.mp4` demo | 90–91 | 0 | 9 | `match=9` |

In the four-second `rogue.mp4` demo the default scan reports only frame 30. With `roguedetect=match=9` it also reports one two-frame event starting at 90. The repository’s fixture generator produces a different clip, `delivery.mp4`, where frame 90 is an ordinary cut.

## Compare pair tolerances on the delivery

```sh
for p in 0 2 3 6; do
  echo "pair=$p"
  ./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
    -an -vf "roguedetect=pair=$p" -f null - 2>&1 |
    sed -n 's/^.*] start=/start=/p'
done
```

The scan skips the pair at six seconds for values 0 and 2 and records it for 3 and 6. Raising `match` to 9 alone leaves this pair undetected.

When adjusting thresholds, keep a known fault, a normal cut and an intentional flash in the test footage. Count missed events and unwanted flags after each change. Lowering `match` requires a closer return. Raising `threshold` requires a larger change. Small damaged regions, flat pictures and changes confined to color can escape the grayscale hash at any setting.

---

[Guide home](Home.md) · [Usage](Usage.md) · [Metadata and reports](Metadata-and-reports.md)
