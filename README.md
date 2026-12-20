# RogueDetect for FFmpeg

By Christi Kennedy · [Interactive example](https://ensomnia.net/lab/#roguedetect)

[Full changelog](CHANGELOG.md) · [Reproduce the tests](CHANGELOG.md#reproduce-the-delivery-test) · [All commits](https://github.com/groovybits/ffmpeg-roguedetect/commits/main/)

`roguedetect` is an FFmpeg filter that flags one or two frames that interrupt a shot. It compares each frame with its neighbors and checks whether the picture returns to the same shot. It logs the start time and length of each event, adds metadata to the first flagged frame and passes the video through unchanged.

An intentional flash can trigger the filter. A stray frame at a cut can go undetected. Review the pictures around each event before deciding whether to change the edit.

This repository contains a C filter and two patches for building it into FFmpeg. The [9.0.1 patch](source/roguedetect.patch) is used by the build script. The [master patch](source/roguedetect-master.patch) is an unsigned draft for review against [FFmpeg 942a84b4](https://github.com/FFmpeg/FFmpeg/commit/942a84b498609c3213513f16b79865c891c4517e).

[GitHub Wiki](https://github.com/groovybits/ffmpeg-roguedetect/wiki) · [Offline guide](docs/Home.md) · [Options](docs/Options-and-tuning.md) · [Metadata](docs/Metadata-and-reports.md) · [Visual review](docs/Visual-review.md) · [Test results](docs/Testing.md)

## Build and scan

The build script downloads FFmpeg 9.0.1, verifies its SHA-256 digest and builds `ffmpeg-rogue` in the project directory. The system installation stays in place. The recorded build used Apple Silicon and the Xcode command line tools. See [Installation](docs/Installation.md) for offline builds and custom configurations.

```sh
git clone https://github.com/groovybits/ffmpeg-roguedetect.git
cd ffmpeg-roguedetect
sh build.sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

The following command scans the first video stream and writes event lines to standard error. It skips audio and discards the decoded output. The setting `pair=6` allows the two frames of an interruption to differ by up to six hash bits. The default is `pair=0`.

```sh
./ffmpeg-rogue -hide_banner -nostats -i "input.mp4" \
  -map 0:v:0 -an -vf 'roguedetect=pair=6' -f null -
```

For a file of event times and distances, use the [metadata commands](docs/Metadata-and-reports.md).

## Read a detection

![Frames 179 to 182 of delivery.mp4. Two test patterns interrupt a fractal.](docs/images/RogueSequence.png)

In the synthetic `delivery.mp4`, frames 180 and 181 come from an earlier shot. With `pair=6`, the filter reports the following event.

```text
start=180 pts=92160 time=6 length=2 in=24 out=31 return=4
```

At six seconds, the hash changes by 24 bits on entry and 31 bits on exit. The pictures before and after the interruption differ by four bits. The two inserted frames differ by three bits, so the default exact-pair check misses them. The lowest `pair` value that finds them is 3.

**The separate four-second `rogue.mp4` demo uses a different test.** Its default scan reports frame 30. The two frames at 90 and 91 have identical hashes, but the surrounding frames differ by nine bits. Raising `match` from its default of 8 to 9 adds one event at frame 90 with `length=2`. The [tuning guide](docs/Options-and-tuning.md) explains which pictures each option compares.

## Reproduce the delivery test

The generator replaces three synthetic videos in `fixtures/`. It needs a separate `ffmpeg` with libx264 and `ffprobe` on PATH. The regression script requires Python 3.10 or newer.

```sh
sh fixtures/make-fixtures.sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -an -vf roguedetect=pair=6 -f null -
python3 test_native.py --ffmpeg ./ffmpeg-rogue --fixtures fixtures
```

The table compares the known edits in [the generator](fixtures/make-fixtures.sh) with the [recorded runs](results/). Frame numbers start at zero.

| Frame in `delivery.mp4` | Edit | Defaults | `pair=6` |
|---:|---|:---:|:---:|
| 45 | Intentional one-frame insert | Flagged | Flagged |
| 90 | Cut to a new shot | Skipped | Skipped |
| 135 | Replaced with frame 19 | Flagged | Flagged |
| 180–181 | Replaced with frames 69 and 70 | Skipped | Flagged |
| 225 | Replaced with black | Flagged | Flagged |
| 270 | Replaced with frame 58 at a cut | Skipped | Skipped |
| 315 | Mirrored horizontally | Flagged | Flagged |

The `pair=6` scan finds four of the five planted faults and also flags the deliberate insert. Frame 270 shows a limitation of the return check. The surrounding pictures belong to different shots, so the filter misses the substitution. A reviewer needs the edit context to judge each event.

## Check a flagged frame against a reference

The [Ensomnia demo](https://ensomnia.net/lab/#roguedetect) shows how to review an interruption. When you have a master, [FrameAlign](https://github.com/groovybits/framealign) can also show which flagged frames have a partner. Run this example with the generated fixtures above, Python 3.10+ and `framealign` on PATH. Use fresh output filenames.

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -an \
  -vf 'roguedetect=pair=6,metadata=mode=select:key=lavfi.roguedetect.length,metadata=print:file=-' \
  -f null - > details.txt
framealign --phash mean64 --sadd --temporal fixtures/master.mp4 fixtures/delivery.mp4 -o frames.json
python3 align_events.py details.txt frames.json --side right
```

Choose the side you scanned. Here the delivery is the second input, so it is `right`. Use the same stream and decoded frame order in both commands. The helper reads `lavfi.roguedetect.start` from each record. The printer's `frame:2` means the third event, which starts at delivery frame 180.

On the generated sample, frame 45 matched master frame 45. The two-frame event at 180 stayed together, with separate `distant` gaps at 180 and 181. A missing partner appears as `null`. A gap alone cannot prove a fault. The helper uses only the pairs and gaps in the `framealign/1` report. For a side-by-side comparison and quality measurements on aligned pictures, see [PHAlign](https://github.com/groovybits/ffmpeg-phalign).

## Implementation and scope

The [filter](vf_roguedetect.c) computes a 32 × 32 grayscale thumbnail and the lowest 8 × 8 coefficients of its discrete cosine transform. The filter retains the previous hash and looks ahead by up to two frames. It runs without OpenCV.

The [recorded tests](docs/Testing.md) cover 25 regression checks, 20 pixel formats and 4,103 exact fingerprint comparisons with OpenCV. These results describe synthetic inputs. They do not establish detection accuracy on live feeds. Pixel conversion and floating-point rounding can affect hashes.

## FFmpeg integration

Apply one patch per checkout. Both patches include the same C source, filter registration, Texinfo manual entry and synthetic FATE test. The master draft also increments the libavfilter minor version and updates the Changelog.

For the master draft, start in a clean FFmpeg checkout at the pinned revision above. Place this repository beside it in a directory named `ffmpeg-roguedetect`.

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

The focused FATE test generates eight frames locally. It checks a pair, a single interruption at the last eligible position, fingerprints, timestamps and queue draining. For tests that need external samples, run `make fate-rsync SAMPLES=/path/to/fate-suite` with a dedicated directory, then `make -j4 fate fate-build SAMPLES=/path/to/fate-suite`.

The [manual Linux workflow](.github/workflows/ffmpeg-fate.yml) uses a separate configuration with GPL components, assertions and memory poisoning. It builds and tests locally on the runner without publishing binaries or submitting results.

### Detector regression checks

From this repository, `python3 test_edges.py ./ffmpeg-rogue` checks unused bits in 10- and 12-bit grayscale samples and metadata handling in chained detectors. A second detector clears the six result keys from the first and preserves unrelated metadata.

The sequence test compares the filter against a Python implementation of the decision rules. It uses all 625 four-picture combinations of five fixed images. Across 12 settings it checks 30,000 frames, including their order, nonuniform timestamps and six metadata fields.

```sh
python3 test_sequences.py ./ffmpeg-rogue
```

The [C harness](test_push.c) checks both lookahead settings for streams of zero to twelve frames, with individual and batched pushes. It reads only frames already available at the sink and verifies end of stream. This catches a missing activation that a new downstream request could hide. On Apple Silicon, set `tree` to the configured FFmpeg source directory printed by the build.

```sh
clang -std=c17 -Wall -Wextra -Werror -I"$tree" test_push.c \
  "$tree"/libav*/libav*.a "$tree"/libsw*/libsw*.a -o test_push \
  -lm -lz -lbz2 -liconv -framework CoreFoundation -framework CoreVideo \
  -framework CoreMedia -pthread
./test_push
```

## Development

I used AI to generate the C implementation, tests and documentation from my detection rules.

## License

Copyright (c) 2026 Christi Kennedy. [LGPL-2.1-or-later](LICENSE). See [NOTICE](NOTICE) for copyright and license notices.
