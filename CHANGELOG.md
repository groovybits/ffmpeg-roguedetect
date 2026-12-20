# RogueDetect for FFmpeg · Changelog and tests

By [Christi Kennedy](https://github.com/groovybits)

[Run the tests](#reproduce-the-delivery-test) · [Latest commits](https://github.com/groovybits/ffmpeg-roguedetect/commits/main/) · [Releases](https://github.com/groovybits/ffmpeg-roguedetect/releases)

[Source at 4dbc9ab](https://github.com/groovybits/ffmpeg-roguedetect/tree/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb) · [History through 4dbc9ab](https://github.com/groovybits/ffmpeg-roguedetect/commits/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/) · [Build guide](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/docs/Installation.md) · [Interactive example](https://ensomnia.net/lab/#roguedetect)

RogueDetect flags a one- or two-frame interruption when the surrounding pictures look like the same shot. It records the event on the first suspect frame. A planned flash can meet the rule, and an error at a cut can escape it.

The [build script](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/build.sh) targets **FFmpeg 9.0.1**. That number identifies the host FFmpeg release. The [separate patch for FFmpeg master](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/source/roguedetect-master.patch) is an unsigned draft for [942a84b4](https://github.com/FFmpeg/FFmpeg/commit/942a84b498609c3213513f16b79865c891c4517e).

## Changelog

Changes appear newest first. Each short hash opens the corresponding change. Source and test links below point to the reviewed snapshot.

| Change | What changed and where to check it | Commits |
| --- | --- | --- |
| Reference review | [Map events to FrameAlign](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/align_events.py#L12-L89) using the detector’s original index. Keep both frames of a pair in one event, preserve unmatched frames and reject incomplete maps. [Six unit tests](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/test_align_events.py) cover both input orders and malformed records. | [4dbc9ab](https://github.com/groovybits/ffmpeg-roguedetect/commit/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb) |
| Single-frame substitutions | Added a [controlled substitution test](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/test_footage.py), [summary script](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/summarize.py), [patch checker](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/check-pat.sh) and [results with limitations](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/Checks.md). | [0eed158](https://github.com/groovybits/ffmpeg-roguedetect/commit/0eed158136b947474dc74e0499089b4d871a4149) |
| Review and documentation | Simplified the draft patch message, recorded the development approach and revised the guides for [running and tuning the detector](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/docs/Options-and-tuning.md). | [9b7c908](https://github.com/groovybits/ffmpeg-roguedetect/commit/9b7c90889a87dac294260258528c7129f6179275) [bace4c9](https://github.com/groovybits/ffmpeg-roguedetect/commit/bace4c9df1f0429712107dafa0d04dca7ba3dd19) [86f8f0e](https://github.com/groovybits/ffmpeg-roguedetect/commit/86f8f0e5843000347cb90a130ebc0fead1a0cc33) |
| Filter description and credit | Clarified metadata and hash behavior in the implementation and both patches. Updated the credits and [notices](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/NOTICE). | [ec0860c](https://github.com/groovybits/ffmpeg-roguedetect/commit/ec0860c09f608770e378897f86571286a790ca2f) [d787c62](https://github.com/groovybits/ffmpeg-roguedetect/commit/d787c62b2b9bc9c31275c6e0c96a1a869b04ccee) [b26fa86](https://github.com/groovybits/ffmpeg-roguedetect/commit/b26fa8627695b97f76049b4e844e782cb0424c7e) [ead8633](https://github.com/groovybits/ffmpeg-roguedetect/commit/ead86334eb0c8d0bb676068b8e2c8616f1b53f58) |
| Frame ownership | Documented filter state, frame ownership and queue handling in the C file and both patches. See [activation and draining](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/vf_roguedetect.c#L360-L430). | [e3a7f58](https://github.com/groovybits/ffmpeg-roguedetect/commit/e3a7f5873146b328c2bb4291716bad4ed68aeb6a) [f46feac](https://github.com/groovybits/ffmpeg-roguedetect/commit/f46feace5b55112404ddb6d55f687790a249f1d2) |
| Sequence checks | Corrected the metadata index type and synchronized both patches. Added a [Python comparison of temporal decisions](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/test_sequences.py). Expanded the [manual Linux workflow](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/.github/workflows/ffmpeg-fate.yml) with patch checks, sequences and hardware targets. | [2ef6dbb](https://github.com/groovybits/ffmpeg-roguedetect/commit/2ef6dbb9b07846ef6582d9f36f0845c0321ea46e) [6492ad5](https://github.com/groovybits/ffmpeg-roguedetect/commit/6492ad5b5b4a922630fa686fe42ab323d3f93948) [ead5a3f](https://github.com/groovybits/ffmpeg-roguedetect/commit/ead5a3f5b30cfaf0257fe31a2242b1225eaa31a7) |
| FFmpeg integration | Added the manual Linux workflow and a generated eight-frame FATE test to both integration patches. See the [9.0.1 patch](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/source/roguedetect.patch). | [b0a6872](https://github.com/groovybits/ffmpeg-roguedetect/commit/b0a68723dc4373962b445fbe9f9e05f96720d9ab) [d4afbe2](https://github.com/groovybits/ffmpeg-roguedetect/commit/d4afbe256c6fe71655a7247b957df301473b50aa) |
| Metadata and buffered frames | Cleared old detector tags, masked unused sample bits and fixed draining when an application pushes frames. Added [edge cases](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/test_edges.py), a [C harness](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/test_push.c) and the LGPL-2.1-or-later license. | [5bc8a91](https://github.com/groovybits/ffmpeg-roguedetect/commit/5bc8a910ccd3de085f911f20fce5fd6d6cbd69b6) |
| Evidence and review | Added [recorded checks](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/results/regression.txt), a [fixture generator](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/fixtures/make-fixtures.sh), sample pictures and the [visual review guide](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/docs/Visual-review.md). | [5538557](https://github.com/groovybits/ffmpeg-roguedetect/commit/55385574e5ac92f09d5506f824741d4d02ffa8ca) [e19f989](https://github.com/groovybits/ffmpeg-roguedetect/commit/e19f9899499e13b1bf912c53e2dc6294025de8a2) [d784519](https://github.com/groovybits/ffmpeg-roguedetect/commit/d784519583270246824ae27bab4efd37810c462e) [f1cf8cf](https://github.com/groovybits/ffmpeg-roguedetect/commit/f1cf8cf584b76d5d1479e789a0a15c7f9a9cd028) |
| Initial implementation | Started the project, added the [native decision rule](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/vf_roguedetect.c#L313-L354), local build and regression scripts, then registered the filter in FFmpeg 9.0.1. | [daf0094](https://github.com/groovybits/ffmpeg-roguedetect/commit/daf009447decb652e7db1d7973e54e5ab0767259) [76e96e0](https://github.com/groovybits/ffmpeg-roguedetect/commit/76e96e04c7618652d3f626b7387faeefd92e696c) [eef51d9](https://github.com/groovybits/ffmpeg-roguedetect/commit/eef51d9820c80a1c43d54f7cc6b08520964df509) |

## Reproduce the delivery test

Use a fresh checkout. The generator replaces three videos in `fixtures/`. You need Git, a C compiler, Make, patch, tar with XZ support, curl, shasum or sha256sum, and the zlib, bzip2 and iconv build dependencies. The [installation guide](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/docs/Installation.md) describes the Apple Silicon setup and offline archive option. The tests use Python 3.10 or newer and a separate FFmpeg with libx264 and ffprobe on PATH. The local detector build checks the FFmpeg archive’s SHA-256 digest.

```sh
git clone https://github.com/groovybits/ffmpeg-roguedetect.git
cd ffmpeg-roguedetect
git checkout --detach 4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb
sh build.sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
sh fixtures/make-fixtures.sh
python3 test_native.py --ffmpeg ./ffmpeg-rogue --fixtures fixtures
python3 test_formats.py ./ffmpeg-rogue
python3 test_edges.py ./ffmpeg-rogue
python3 test_sequences.py ./ffmpeg-rogue
python3 -m unittest -v test_align_events
```

The [native suite](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/test_native.py) checks 21 in-memory cases and four fixture cases. Expect [25 checks passed](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/results/regression.txt) and [20 pixel formats passed](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/results/formats.txt). The sequence test compares the C filter with a Python rule over 625 four-picture combinations at 12 settings, or 30,000 frame observations.

Inspect the two scans of the same 360-frame delivery. Frame numbers start at zero.

```sh
for pair in 0 6; do
  ./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
    -map 0:v:0 -an -vf "roguedetect=pair=$pair" -f null -
done
```

| Pair tolerance | Expected event starts | Planted faults found |
| --- | --- | --- |
| 0 bits, the default | 45, 135, 225, 315 | 3 of 5 |
| 6 bits | 45, 135, 180, 225, 315 | 4 of 5 |

Frame 45 is deliberate. The [recorded metadata](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/results/events.txt) shows one event beginning at 180 with length two. The two hashes differ by three bits. Both scans miss the substitution at 270 because it coincides with a cut. The separate interactive clip has a different edit list.

## Check the reference mapping

Use the same decoded frame order and new output filenames. This example uses [FrameAlign 0.3.0-alpha.8](https://github.com/groovybits/framealign/blob/f6822e2a07919aba4c91e1c2e9a83f7c19294de3/README.md) with Rust 1.75 or newer and Cargo. Run from the RogueDetect checkout after generating the fixtures.

```sh
git clone https://github.com/groovybits/framealign.git
git -C framealign checkout --detach f6822e2a07919aba4c91e1c2e9a83f7c19294de3
(cd framealign && cargo build --locked --offline --release)
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 -an \
  -vf 'roguedetect=pair=6,metadata=mode=select:key=lavfi.roguedetect.length,metadata=print:file=-' \
  -f null - > details.txt
framealign/target/release/framealign --phash mean64 --sadd --temporal \
  fixtures/master.mp4 fixtures/delivery.mp4 -o frames.json
python3 align_events.py details.txt frames.json --side right
```

The delivery is the right input. The third selected record has header `frame:2` and detector tag `lavfi.roguedetect.start=180`. In the [worked example](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/README.md#check-a-flagged-frame-against-a-reference), 45 pairs with master frame 45. Frames 180 and 181 stay in one event with a separate `distant` gap for each. A missing partner alone cannot establish why a picture differs.

## Reproduce a compression check with generated sources

This separate test requires FFV1 and the FFmpeg test sources. The script replaces eight individual frames in a 192-frame sequence, then tests the raw sequence and three H.264 encodes. Each hit must start at the exact planted index and have length one. Run from the checkout root with unused output filenames.

```sh
ffmpeg -v error -f lavfi -i 'testsrc2=s=320x180:r=24:d=8' -c:v ffv1 source.mkv
ffmpeg -v error -f lavfi -i 'smptebars=s=320x180:r=24:d=8' -c:v ffv1 donor.mkv
python3 test_footage.py ./ffmpeg-rogue source.mkv donor.mkv > trial.jsonl
python3 summarize.py trial.jsonl
cat trial.jsonl
```

An example run with FFmpeg 9.0.1 and the 9.0.1-rogue1 detector produced the following results.

| Version | Black replacements | Color bars | Missed indices | Flags on unmodified control |
| --- | --- | --- | --- | --- |
| Raw | 4/4 | 3/4 | 132 | 0 |
| CRF 18 | 4/4 | 3/4 | 132 | 0 |
| CRF 32 | 4/4 | 3/4 | 132 | 0 |
| CRF 44 | 3/4 | 1/4 | 60, 84, 132, 180 | 0 |

That is **25 of 32 occurrences** across four versions of the same eight edits. Frame 132 escaped every scan. The [earlier study](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/Checks.md#recorded-results) reported 190 of 192 occurrences using 48 distinct edits across six other excerpts. The original excerpts are outside the repository. The two studies use different pictures, and neither establishes a live-feed detection rate.

## Additional evidence

- The [video fingerprint log](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/results/opencv.txt) records 3,240 exact comparisons and the [seeded grayscale log](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/results/random.txt) records 863. The [OpenCV instructions](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/docs/Testing.md#compare-fingerprints-with-opencv) require NumPy and an OpenCV build with `cv2.img_hash`. These are fingerprint comparisons, including several views of the same clips.
- The [integration commands](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/README.md#ffmpeg-integration) cover the focused FATE target, C push harness and larger FFmpeg suite. The [patch-check record](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/Checks.md#check-the-patches) reports local metadata comparisons and explains why the external sample suite remained unverified.
- Run `sh benchmark.sh` to repeat the [five-second throughput test](https://github.com/groovybits/ffmpeg-roguedetect/blob/4dbc9ab6770be76530fa27b8ea8a62c4cb02eadb/results/benchmark.txt). It sends generated video to a null output and excludes capture, network and delivery encoding costs.
