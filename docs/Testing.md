# Testing

The checks below use generated video and fixed test images. They measure specific decisions, pixel and timestamp preservation, and fingerprint agreement. Detection accuracy on live feeds remains unmeasured.

## Run the core checks

Run these commands from the repository root with the patched executable at `./ffmpeg-rogue`. The scripts use Python 3.10 or later and its standard library.

```sh
python3 test_native.py --ffmpeg ./ffmpeg-rogue
python3 test_formats.py ./ffmpeg-rogue
```

The first command runs 21 cases covering short streams, hard cuts, threshold boundaries, variable timestamps and end-of-stream behavior. The second compares FFmpeg’s `framehash` output with and without the detector for ten frames in each of 20 pixel formats.

## Exercise the video fixtures

Run `sh fixtures/make-fixtures.sh` to replace `master.mp4`, `delivery.mp4` and `redelivery.mp4` in `fixtures/`. This step needs a separate `ffmpeg` with libx264 and `ffprobe` on PATH. Each clip contains 360 frames at 30 fps.

```sh
python3 test_native.py --ffmpeg ./ffmpeg-rogue --fixtures fixtures
```

The expected final line is `25 checks passed`. The delivery tests check event starts, event lengths and preservation of pixels and timestamps. The redelivery check verifies the deliberate insert. These four checks bring the total from 21 to 25.

| Clip | Settings | Expected event starts, counting from zero |
|---|---|---|
| `delivery.mp4` | Defaults | 45, 135, 225, 315 |
| `delivery.mp4` | `pair=6` | 45, 135, 180, 225, 315 |
| `redelivery.mp4` | Defaults | 45 |

Frame 45 is intentional. The two frames starting at 180 differ by three hash bits. The substitution at frame 270 coincides with a hard cut and escapes both delivery scans. With `pair=6`, four of the five planted faults appear in the event list alongside the intentional insert.

The [integration notes](../README.md#ffmpeg-integration) cover the focused FATE test, the Python comparison across 30,000 frames, metadata and padding checks, and the C test for applications that push frames into a filter graph.

## Compare fingerprints with OpenCV

These optional scripts need NumPy and an OpenCV build with `cv2.img_hash`. The video comparison also uses `ffmpeg` and `ffprobe`. The compiled filter runs independently of OpenCV.

```sh
python3 check_random.py
for mode in y bgra bgr24; do
  for clip in fixtures/master.mp4 fixtures/delivery.mp4 fixtures/redelivery.mp4; do
    python3 check_opencv.py "$clip" --native ./ffmpeg-rogue --pixels "$mode"
  done
done
```

The [video results](../results/opencv.txt) record 3,240 exact matches with OpenCV 4.14.0 on Apple Silicon. They use the same three clips in three pixel representations. The [seeded grayscale results](../results/random.txt) record 863 exact matches across 13 image sizes. The total of 4,103 counts fingerprint comparisons, including repeated views of the same material.

## Measure throughput

`sh benchmark.sh` processes five seconds of generated video at 60 fps with one filter thread and null output. It runs each size with and without the detector. One [recorded Apple Silicon run](../results/benchmark.txt) reached 11.9× real time at 1080p and 2.83× at 4K with detection enabled. The measurement excludes camera capture, network transport and production encoding.

---

[Guide home](Home.md) · [How it works](How-it-works.md) · [Troubleshooting](Troubleshooting.md)
