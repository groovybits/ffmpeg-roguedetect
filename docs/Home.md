# RogueDetect guide

RogueDetect marks short, unexpected changes in video as it passes through FFmpeg. The filter reports when an interruption started and how many frames it lasted. Review the pictures to decide whether the change was intentional.

![Color bars interrupt a fractal for two frames](images/RogueSequence.png)

## Start with a scan

1. [Build the native filter](Installation.md) and verify that FFmpeg recognizes it.
2. [Scan an export](Usage.md) and compare the event list with a corrected version.
3. [Review the surrounding pictures](Visual-review.md) and export a contact sheet.

## Reference

| Topic | Use it to |
|---|---|
| [Options and tuning](Options-and-tuning.md) | Choose a sensitivity and catch similar two-frame intrusions. |
| [Metadata and reports](Metadata-and-reports.md) | Export timestamps, Hamming distances and fingerprints. |
| [How it works](How-it-works.md) | Follow the DCT and the one- and two-frame decision rules. |
| [Testing](Testing.md) | Reproduce the controlled clips, reference checks and benchmark. |
| [Troubleshooting](Troubleshooting.md) | Diagnose missing events, false alarms and timing differences. |

## Read a real event

```text
start=180 pts=92160 time=6 length=2 in=24 out=31 return=4
```

At six seconds the picture changes by 24 bits. Two test cards appear, followed by a 31-bit change. The original shot returns within four bits of its earlier fingerprint. The two test cards differ by three bits, so this event requires a pair tolerance of at least three with the other defaults.

[Repository](../README.md) · [Native source](../vf_roguedetect.c) · [Integration patch](../source/roguedetect.patch)
