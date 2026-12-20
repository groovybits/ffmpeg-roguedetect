# RogueDetect guide

By Christi Kennedy

The `roguedetect` filter adds frame metadata and log entries for short interruptions in a shot. It runs in a patched FFmpeg build. Each event identifies one or two frames to review against the surrounding footage.

![Two frames from an earlier shot interrupt the fractal in delivery.mp4](images/RogueSequence.png)

## Read the log

This entry comes from a scan of the generated `delivery.mp4` with `pair=6`.

```text
start=180 pts=92160 time=6 length=2 in=24 out=31 return=4
```

Frame 180 starts at six seconds. The event spans two frames. Their fingerprints differ by three bits. The changes into and out of the pair measure 24 and 31 bits, and the surrounding frames differ by four bits. The two inserted pictures came from frames 69 and 70 of the master.

## Run a scan

1. [Build the filter](Installation.md) and confirm that FFmpeg lists its six options.
2. [Scan a recording](Usage.md) and compare the event starts in two exports.
3. [Inspect an event](Visual-review.md) with its neighboring frames.

## Reference

| Guide | What it covers |
|---|---|
| [Options and tuning](Options-and-tuning.md) | Return distance, pair tolerance and the two sample timelines |
| [Metadata and reports](Metadata-and-reports.md) | Frame indices, timestamps, event lengths and fingerprints |
| [How it works](How-it-works.md) | Thumbnail generation, the hash and the decision rules |
| [Testing](Testing.md) | Synthetic edits, OpenCV comparisons and benchmark conditions |
| [Troubleshooting](Troubleshooting.md) | Missing events, false alarms and timing differences |

[Repository](../README.md) · [Native source](../vf_roguedetect.c) · [Integration patch](../source/roguedetect.patch)
