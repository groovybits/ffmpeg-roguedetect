# Troubleshooting

## FFmpeg reports “No such filter”

Check the executable used to process the recording.

```sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

The patched build lists `threshold`, `match`, `maxframes`, `pair`, `hash` and `log`. A command starting with plain `ffmpeg` may select another installation. An application that embeds its own libavfilter also needs a build containing the filter.

## The scan finishes silently

Event lines use FFmpeg’s informational log level on standard error. Both `-v error` and `roguedetect=log=0` hide those lines. Print event metadata directly to standard output to check detection separately.

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -map 0:v:0 -an \
  -vf 'roguedetect=pair=6,metadata=print:key=lavfi.roguedetect.length:file=-' \
  -f null -
```

The recorded delivery produces five entries. If a scan ends with an empty report, check FFmpeg’s exit status and the selected video stream. With `hash=1`, the [fingerprint report](Metadata-and-reports.md#export-every-fingerprint) shows whether frames reached the filter.

## A visible interruption is missing

| Observation | What to check |
|---|---|
| Two inserted frames differ slightly | The default `pair=0` requires identical hashes. In `delivery.mp4`, the pair at 180–181 needs at least `pair=3`. |
| The two inserted frames match each other | Check the return distance between the outer frames. In the separate `rogue.mp4` demo, the pair at 90–91 needs `match=9` because the default limit is 8. |
| A fault lands on a cut | The shots on either side may fail the return check. Compare the edit boundary with the approved version. |
| Only a small region or the color changes | The grayscale thumbnail can lose this information. A cropped inspection can make a localized change easier to see. |
| A uniform frame changes brightness | Flat black and white pictures can share a hash. Use a dedicated black-frame test to check for black frames. |
| A fault spans more than two frames or touches an endpoint | The detector tests lengths of one or two frames and needs a picture on each side. |

## Too many alerts

Inspect the reported distances before tuning. Raising `threshold` requires a stronger change. Lowering `match` demands a closer return. Setting `pair=0` restores exact matching within a pair. Deliberate flashes and one-frame edits can still trigger alerts.

## Frame positions or hashes differ between runs

The filter starts counting at zero each time it initializes. Seeking, trimming, frame-rate conversion and filter reinitialization can change that count. For variable-rate footage, use the recorded presentation timestamp.

Compare hashes using the same decoded pixels, orientation and color conversion. Stored luma and grayscale converted from BGRA can differ. If the resolution or pixel format changes, allow FFmpeg to reinitialize the filter graph or process each stable section separately.

---

[Guide home](Home.md) · [Testing](Testing.md)
