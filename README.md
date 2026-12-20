# RogueDetect for FFmpeg

Find the frame that flashed by. `roguedetect` is a native C filter for FFmpeg that marks one- or two-frame interruptions and reports their timestamps. It preserves picture data and timing. The filter runs without OpenCV or the NDI SDK.

![A pair of color bars interrupts two views of the same fractal](docs/images/RogueSequence.png)

At 6 seconds, two test cards interrupt a shot. The pictures on either side differ by just four hash bits. The inserted pictures differ from each other by three, so the default exact-pair check skips them. With `pair=6` the filter reports one event.

```text
start=180 pts=92160 time=6 length=2 in=24 out=31 return=4
```

[GitHub Wiki](https://github.com/groovybits/ffmpeg-roguedetect/wiki) · [Offline guide](docs/Home.md) · [Options](docs/Options-and-tuning.md) · [Metadata](docs/Metadata-and-reports.md) · [Visual review](docs/Visual-review.md) · [Test results](docs/Testing.md)

## Build and scan

Tested on Apple Silicon with FFmpeg 9.0.1 and the Xcode command line tools. The build script downloads a pinned FFmpeg release, checks SHA-256 and compiles a separate `ffmpeg-rogue` executable. It leaves the system installation alone.

```sh
git clone https://github.com/groovybits/ffmpeg-roguedetect.git
cd ffmpeg-roguedetect
sh build.sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

Scan the first video stream in your recording.

```sh
./ffmpeg-rogue -hide_banner -nostats -i "input.mp4" \
  -map 0:v:0 -an -vf 'roguedetect=pair=6' -f null -
```

The log goes to standard error. The null output discards the analyzed stream. To save a machine-readable report, use the [metadata commands](docs/Metadata-and-reports.md).

## Try the controlled test

The sample generator requires a separate `ffmpeg` with libx264 and `ffprobe` on PATH. It writes three synthetic videos to `fixtures/`. The regression script needs Python 3.10 or newer.

```sh
sh fixtures/make-fixtures.sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -an -vf roguedetect=pair=6 -f null -
python3 test_native.py --ffmpeg ./ffmpeg-rogue --fixtures fixtures
```

| Frame | Meaning | Default | With `pair=6` |
|---:|---|:---:|:---:|
| 45 | Intentional insert | Flag | Flag |
| 90 | Normal cut | Skip | Skip |
| 135 | Earlier picture appears | Flag | Flag |
| 180–181 | Two similar pictures intrude | Skip | Flag |
| 225 | Black picture | Flag | Flag |
| 270 | Wrong picture exactly at a cut | Skip | Skip |
| 315 | Mirrored picture | Flag | Flag |

A flag means **review this moment**. An intentional insert can resemble a defect. Errors at cuts can escape the return test. The filter neither repairs frames nor diagnoses the hardware or encoder.

## Source and verification

The implementation builds on the temporal comparison in [ndi_phash_cleaner](https://github.com/groovybits/ndi_phash_cleaner). The [C source](vf_roguedetect.c) computes a 64-bit DCT hash. The [integration patch](source/roguedetect.patch) adds the filter, build registration and FFmpeg documentation. The [installation guide](docs/Installation.md) covers offline builds and integration into another FFmpeg build.

The [recorded runs](results/) cover 25 regression tests, 20 pixel formats and 4,103 exact fingerprint comparisons against OpenCV. These checks use synthetic material. Real recordings still need visual review.
