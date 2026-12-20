# Usage

Use `roguedetect` to find one or two pictures that briefly interrupt a shot. The filter looks for a large change followed by a return to a visually similar picture. It preserves the decoded frames and their timestamps.

## Check the build

Run these commands from the project root with the patched executable. To create the sample clips in `fixtures/`, run `sh fixtures/make-fixtures.sh` using a separate FFmpeg installation with libx264 and ffprobe.

```sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

The help output should list `threshold`, `match`, `maxframes`, `pair`, `hash` and `log`. If FFmpeg reports an unknown filter, check that the command points to the patched executable.

## Scan a recording

```sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -map 0:v:0 -an -vf roguedetect -f null -
```

Replace `fixtures/delivery.mp4` with a quoted path to scan your own file. This command decodes the first video stream, skips audio and discards the video after analysis. FFmpeg writes event lines to standard error.

The sample produces four candidates with default settings. The FFmpeg log prefixes are omitted here.

```text
start=45 pts=23040 time=1.5 length=1 in=26 out=30 return=6
start=135 pts=69120 time=4.5 length=1 in=29 out=25 return=4
start=225 pts=115200 time=7.5 length=1 in=17 out=20 return=3
start=315 pts=161280 time=10.5 length=1 in=52 out=51 return=5
```

At 4.5 seconds, the picture changes by 29 hash bits and changes again by 25. The pictures on either side differ by only four bits. That quick return makes frame 135 worth inspecting.

## Include similar two-frame inserts

```sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -an -vf 'roguedetect=pair=6' -f null -
```

This run also finds the two-picture interruption beginning at frame 180. Only the first picture carries the event tag.

## Verify a new export

```sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/redelivery.mp4 \
  -an -vf 'roguedetect=pair=6' -f null -
```

Only frame 45 remains. It is a deliberate one-frame insert shared by both edits. Review each candidate in context. The wrong picture at frame 270 sits at a scene cut and escapes both scans because the surrounding shots differ.

---

[Guide home](Home.md) · [Installation](Installation.md) · [Options and tuning](Options-and-tuning.md)
