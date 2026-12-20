# Testing

## Run the checks

Run these commands from the repository root with the patched executable at `./ffmpeg-rogue`. The core checks use Python 3.10 or later and its standard library.

```sh
python3 test_native.py --ffmpeg ./ffmpeg-rogue
python3 test_formats.py ./ffmpeg-rogue
```

The first command runs 21 generated cases covering short streams, hard cuts, exact threshold boundaries, nonzero variable timestamps and end-of-stream behavior. The second compares decoded frame hashes and timing with and without the filter across 20 pixel formats.

## Exercise the video fixtures

If the three sample clips are missing, run `sh fixtures/make-fixtures.sh`. It regenerates and replaces `master.mp4`, `delivery.mp4` and `redelivery.mp4` under `fixtures/`. This step needs `ffmpeg` with libx264 and `ffprobe` on the executable search path.

```sh
python3 test_native.py --ffmpeg ./ffmpeg-rogue --fixtures fixtures
```

The expected final line is `25 checks passed`. The 12-second clips contain 360 frames each. The reported frame indices start at zero.

| Clip | Settings | Expected event starts |
|---|---|---|
| Delivery | Defaults | 45, 135, 225, 315 |
| Delivery | `pair=6` | 45, 135, 180, 225, 315 |
| Clean re-encode | Defaults | 45 |

Frame 45 is intentional. The two pictures starting at 180 differ by three hash bits. A wrong picture at 270 coincides with a hard cut and escapes both scans. The five alerts with `pair=6` cover four of the five planted faults plus the intentional insert.

## Compare against OpenCV

These optional checks need NumPy and an OpenCV build with `cv2.img_hash`. The video comparison also uses `ffmpeg` and `ffprobe`. The native filter itself runs independently of OpenCV.

```sh
python3 check_random.py
for mode in y bgra bgr24; do
  for clip in fixtures/master.mp4 fixtures/delivery.mp4 fixtures/redelivery.mp4; do
    python3 check_opencv.py "$clip" --native ./ffmpeg-rogue --pixels "$mode"
  done
done
```

On Apple Silicon, all 3,240 video comparisons and 863 seeded grayscale comparisons matched OpenCV 4.14.0 exactly. These checks measure fingerprint agreement. Detection accuracy still depends on footage and thresholds.

## Measure throughput

`sh benchmark.sh` runs a five-second, 60 fps synthetic source with one filter thread and a null output. One Apple Silicon run reached 11.9× real time at 1080p and 2.83× at 4K with detection enabled. Camera capture, network transport and production encoding are outside this measurement.

---

[Guide home](Home.md) · [How it works](How-it-works.md) · [Troubleshooting](Troubleshooting.md)
