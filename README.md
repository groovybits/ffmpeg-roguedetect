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

## FFmpeg integration

The default build uses the [9.0.1 patch](source/roguedetect.patch). The
[master patch](source/roguedetect-master.patch) is a separate, unsigned
review draft for [FFmpeg 942a84b4](https://github.com/FFmpeg/FFmpeg/commit/942a84b498609c3213513f16b79865c891c4517e).
Use one patch per checkout. Both include the same C file, filter registration,
Texinfo manual and a synthetic FATE test. The master patch also updates
the libavfilter minor version and Changelog.

From a clean FFmpeg checkout at that revision, with this repository
in the adjacent directory named `ffmpeg-roguedetect`, run the following.

```sh
patchfile=../ffmpeg-roguedetect/source/roguedetect-master.patch
git apply --check --whitespace=error "$patchfile"
git apply "$patchfile"
cmp libavfilter/vf_roguedetect.c ../ffmpeg-roguedetect/vf_roguedetect.c
./configure --disable-autodetect --disable-doc --disable-ffplay --disable-debug
make -j4 ffmpeg ffprobe
make fate-filter-metadata-roguedetect
make -j4 fate fate-build fate-hw
```

The focused test generates all eight frames locally. It checks a pair,
a single interruption at the last possible position, hashes, timestamps
and draining. For the external tests, sync the official samples into a
dedicated directory with `make fate-rsync SAMPLES=/path/to/fate-suite`,
then use `make -j4 fate fate-build SAMPLES=/path/to/fate-suite`.
The [manual Linux workflow](.github/workflows/ffmpeg-fate.yml) builds
a separate test configuration with GPL components, assertions and
memory poisoning. It does not publish binaries or submit results.

From this repository, `python3 test_edges.py ./ffmpeg-rogue` checks
metadata isolation between chained detectors and padding in 10- and
12-bit grayscale samples. A second detector replaces the first one's
six result keys. Other frame metadata passes through. The C harness
in [test_push.c](test_push.c) exercises applications that push frames
through libavfilter without requesting more input from the sink.

### Detector regression checks

The command below runs a reference implementation of the temporal rules
against every four-picture sequence drawn from five fixed images.
Each run checks 30,000 frames across 12 option combinations. It also
checks frame order, nonuniform timestamps and the six metadata fields.

```sh
python3 test_sequences.py ./ffmpeg-rogue
```

The API harness exercises both lookahead modes for streams of zero to
twelve frames, with individual and batched pushes. A sink requesting
more input can mask a missed activation, so the harness reads only
already available frames and checks for EOF. On Apple Silicon, set
`tree` to the configured FFmpeg source directory printed by the build.

```sh
clang -std=c17 -Wall -Wextra -Werror -I"$tree" test_push.c \
  "$tree"/libav*/libav*.a "$tree"/libsw*/libsw*.a -o test_push \
  -lm -lz -lbz2 -liconv -framework CoreFoundation -framework CoreVideo \
  -framework CoreMedia -pthread
./test_push
```

### Design and review notes

A cut detector reports a large transition. RogueDetect requires a
similar picture on the far side of the candidate interval. This helps
separate a brief interruption from the start of a new shot. The strict
pair rule preserves the original detector's behavior. Similar but
nonidentical pairs must also have a strong change on exit.

The area averages preserve the reference resize's edge weights and
rounding. A fixed 32 by 32 thumbnail and a partial DCT avoid a second
full-size frame buffer or a dependency on a separate image library.
Only the low 8 by 8 coefficients are needed. The detector keeps a
previous hash and delays output by at most two pictures. Results
near a rounding boundary can depend on pixel conversion and compiler
floating-point behavior. Test-vector agreement does not establish
accuracy on live feeds.

## License and provenance

Copyright (c) 2026 Christi Kennedy. Original project contributions are distributed under
the [GNU Lesser General Public License v2.1](LICENSE) or any later version
(`LGPL-2.1-or-later`). The [notice](NOTICE) preserves the earlier MIT
attribution. FFmpeg components retain their own licenses.

The detection rules come from [ndi_phash_cleaner](https://github.com/groovybits/ndi_phash_cleaner).
OpenAI Codex generated the native implementation, tests and documentation
using those rules and project instructions. The upstream patch is a draft
for human review. It has no developer sign-off or upstream endorsement.
