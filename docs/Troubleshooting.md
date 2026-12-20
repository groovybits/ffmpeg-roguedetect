# Troubleshooting

## FFmpeg reports “No such filter”

Check the executable that will actually process the footage.

```sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

The patched build lists `threshold`, `match`, `maxframes`, `pair`, `hash` and `log`. A shell command starting with plain `ffmpeg` may pick up a different installation. An application that embeds its own libavfilter also needs a build containing the filter.

## The scan finishes silently

Candidate log lines use FFmpeg's informational level on standard error. Both `-v error` and `roguedetect=log=0` hide those lines. For a simple check, print the event metadata directly to standard output.

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -map 0:v:0 -an \
  -vf 'roguedetect=pair=6,metadata=print:key=lavfi.roguedetect.length:file=-' \
  -f null -
```

The fixture should produce five entries. If your own file produces none, confirm the selected video stream and inspect per-frame hashes with `hash=1`.

## The report misses a visible glitch

- **Two slightly different frames.** The default requires identical interior hashes. Try `roguedetect=pair=6` and check the neighboring frames.
- **A fault exactly at a cut.** The two surrounding shots differ, so the return test can fail. Inspect the edit boundary against the approved version.
- **A flat or localized error.** Uniform black and white pictures can share a hash. Small regions and color-only changes may have little effect on the thumbnail. Use a dedicated black-frame test or analyze a cropped region separately.
- **A longer interruption.** The longest supported candidate spans two frames. The first and last pictures of a stream also lack one of the required neighbors.

## Too many alerts

Inspect the reported distances before tuning. Raising `threshold` requires a stronger change. Lowering `match` demands a closer return. Reverting `pair` to zero restores exact interior matching. Deliberate flashes and one-frame cuts can still trigger alerts.

## Frame positions or hashes differ between runs

Filter indices count frames from zero at initialization. Seeking, trimming, frame-rate conversion and filter reinitialization can change that count. For variable-rate footage use the recorded presentation timestamp to locate the picture.

For hash comparisons, use the same decoded pixels, orientation and color conversion. The Y plane and a grayscale conversion from BGRA may differ. If resolution or format changes partway through a stream, allow FFmpeg to reinitialize the filtergraph or process each stable section separately.

---

[Guide home](Home.md) · [Testing](Testing.md)
