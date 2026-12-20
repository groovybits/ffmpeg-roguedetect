# Metadata and reports

Use FFmpeg's `metadata` filter immediately after `roguedetect` to capture machine-readable results. Every event is attached to its first suspect picture. A two-frame event produces one record.

## Save the event times and lengths

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -an \
  -vf 'roguedetect=pair=6,metadata=print:key=lavfi.roguedetect.length:file=-' \
  -f null - > events.txt
```

The report contains five entries. The third covers frames 180 and 181.

```text
frame:180  pts:92160   pts_time:6
lavfi.roguedetect.length=2
```

`pts` is the presentation timestamp in filter-link time-base units. `pts_time` expresses it in seconds. On variable-frame-rate material, use the timestamp to locate the event.

## Save all fields for suspect pictures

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

**Use `lavfi.roguedetect.start` for the frame index.** In this command, the selector passes only flagged pictures to the printer. Its header counts those pictures from zero, so `frame:2` refers to the third event.

| Key suffix | Meaning |
|---|---|
| `start` | Zero-based picture index since the detector initialized |
| `length` | Number of suspect pictures, either 1 or 2 |
| `in` | Bit distance from the preceding picture to the first suspect |
| `out` | Bit distance from the last suspect to the following picture |
| `return` | Bit distance between the two surrounding pictures |
| `hash` | Optional 64-bit fingerprint written on every picture when enabled |

## Export all fingerprints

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

The commands send reports to standard output and errors to standard error. Shell redirection replaces existing files with the same names. Check FFmpeg's exit status before interpreting an empty report. Save the report separately because encoding may discard filter metadata.

---

[Guide home](Home.md) · [Options and tuning](Options-and-tuning.md) · [Visual review](Visual-review.md)
