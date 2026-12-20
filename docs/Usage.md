# Usage

Run the commands from the project root. The [installation guide](Installation.md) covers the patched executable and the fixture generator. To create the three sample clips, run `sh fixtures/make-fixtures.sh` with a separate `ffmpeg` that includes libx264 and with `ffprobe` on PATH.

## Check the executable

```sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

The help output should list `threshold`, `match`, `maxframes`, `pair`, `hash` and `log`. If the filter is unknown, check which executable is running.

## Scan a recording with the defaults

```sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -map 0:v:0 -an -vf roguedetect -f null -
```

Replace `fixtures/delivery.mp4` with a quoted path to scan another recording. This command decodes the first video stream, skips audio and discards the video after analysis. FFmpeg writes event lines to standard error.

Here are the four event lines from the generated delivery, with FFmpeg’s log prefixes omitted.

```text
start=45 pts=23040 time=1.5 length=1 in=26 out=30 return=6
start=135 pts=69120 time=4.5 length=1 in=29 out=25 return=4
start=225 pts=115200 time=7.5 length=1 in=17 out=20 return=3
start=315 pts=161280 time=10.5 length=1 in=52 out=51 return=5
```

Frame 135 starts at 4.5 seconds. The hash changes by 29 bits on entry and 25 bits on exit. Frames 134 and 136 differ by four bits, within the default return limit of eight. The generator placed a copy of frame 19 at this position.

## Include pairs with different hashes

```sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -an -vf 'roguedetect=pair=6' -f null -
```

The scan adds one event at frame 180. The two suspect frames differ by three bits, above the default `pair=0` and within the requested `pair=6`. The filter records the event on the first frame with `length=2`.

## Compare the clean re-encode

```sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/redelivery.mp4 \
  -an -vf 'roguedetect=pair=6' -f null -
```

The scan of `redelivery.mp4` reports only frame 45. This deliberate one-frame insert appears in both versions. The wrong picture at frame 270 in the delivery sits at a cut and escapes both settings. The surrounding shots differ too much to satisfy the return rule.

---

[Guide home](Home.md) · [Installation](Installation.md) · [Options and tuning](Options-and-tuning.md)
