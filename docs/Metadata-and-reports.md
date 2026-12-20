# Metadata and reports

Place FFmpeg’s `metadata` filter immediately after `roguedetect`. Each event puts five tags on its first suspect frame. A two-frame event produces one record with `length=2`. The optional `hash` tag is independent of event detection.

## Save event times and lengths

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -an \
  -vf 'roguedetect=pair=6,metadata=print:key=lavfi.roguedetect.length:file=-' \
  -f null - > events.txt
```

The recorded delivery produces five entries. The third covers frames 180 and 181.

```text
frame:180  pts:92160   pts_time:6
lavfi.roguedetect.length=2
```

The `pts` field is the presentation timestamp in the filter link’s time base. The `pts_time` field gives seconds. On variable-frame-rate material, use the timestamp to locate the event.

## Save all fields for flagged frames

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -an \
  -vf 'roguedetect=pair=6,metadata=mode=select:key=lavfi.roguedetect.length,metadata=print:file=-' \
  -f null - > details.txt
```

```text
frame:2    pts:92160   pts_time:6
lavfi.roguedetect.start=180
lavfi.roguedetect.length=2
lavfi.roguedetect.in=24
lavfi.roguedetect.out=31
lavfi.roguedetect.return=4
```

**Read the original detector index from `lavfi.roguedetect.start`.** The selector sends only flagged frames to the printer. Its header counts those frames from zero, so `frame:2` means the third event. The detector saw that event at frame 180.

| Key suffix | Meaning |
|---|---|
| `start` | Zero-based frame index since this detector initialized |
| `length` | One or two suspect frames |
| `in` | Bit distance from the preceding frame to the first suspect frame |
| `out` | Bit distance from the last suspect frame to the following frame |
| `return` | Bit distance between the two surrounding frames |
| `hash` | Optional 64-bit fingerprint written on every frame when enabled |

Each key begins with `lavfi.roguedetect.`. If two detectors are chained, the second clears the first detector’s six keys. Print the first set of results before the second detector if both reports are needed.

## Export every fingerprint

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -an \
  -vf 'roguedetect=hash=1,metadata=print:key=lavfi.roguedetect.hash:file=-' \
  -f null - > hashes.txt
```

```text
frame:180  pts:92160   pts_time:6
lavfi.roguedetect.hash=97f09d0f238d9d62
frame:181  pts:92672   pts_time:6.033333
lavfi.roguedetect.hash=97f09d4f638d9d63
```

The two hashes differ by three bits. The event fields omit this interior distance, so use the fingerprint report to check a pair.

Each command redirects standard output to a text file and leaves errors on standard error. Redirection replaces an existing file of the same name. Check FFmpeg’s exit status before interpreting an empty report. Keep the report separately because encoding can discard filter metadata.

---

[Guide home](Home.md) · [Options and tuning](Options-and-tuning.md) · [Visual review](Visual-review.md)
