# RogueDetect checks

Christi Kennedy · 20 December 2026

## Measure one-frame substitutions

Use Python 3.10 or later, stock FFmpeg with libx264 on PATH, a RogueDetect build, and two different local videos. Each excerpt needs at least eight seconds after its start. Run the following from the directory containing the two Python scripts.

```sh
python3 test_footage.py /path/to/ffmpeg-rogue-detect first.mp4 second.mp4 \
    --start 8 --donor-start 3 > trial.jsonl
python3 summarize.py trial.jsonl
```

The test normalizes each excerpt to 192 frames at 24 fps in 320 x 180 YUV420P. It replaces frames 12, 60, 108 and 156 with black and frames 36, 84, 132 and 180 with same-index pictures from the second clip. Every other picture is unchanged before encoding.

Each of the original and edited sequences runs through default RogueDetect before compression and after independent H.264 encodes at CRF 18, 32 and 44. The script checks the decoded frame count, event index and length. A hit requires the exact planted index and a length of one. Media stays in process memory and pipes. Reports contain indices and counts.

Control events need visual review. An unmodified excerpt can contain original edits and artifacts. Four encodes of one event are correlated observations. The measured recovery describes only these particular substitutions. It cannot establish a general false-positive rate, distinguish intentional inserts, or cover live network faults.

## Check the patches

Use a trusted checkout of the target FFmpeg revision. In the following commands, TREE points to that checkout and PATCH points to one corresponding patch.

```sh
sh check-pat.sh "$TREE/tools/patcheck" "$PATCH"
```

The helper copies the checker and patch to a temporary directory. It prefers GNU grep. On this Mac, BSD grep rejects empty alternatives. The adapter rewrites only unescaped empty final alternatives as zero repetitions of the literal x. For BSD xargs it converts newline delimiters to NUL for the single line-by-line operation. It treats diagnostics on stderr as failures.

The two runs produced advisory hints. They identify the compiler's predefined clang macro, an initializer brace, prose and make rules parsed as declarations, and variable guesses that include comment text, constants, option fields and outputs passed by address. Only the release backport lacks a changelog entry. The upstream draft contains one.

The separate local verification applied both patches with strict whitespace checks to the corresponding original files, confirmed that the added C files match, recompiled them and linked each object with the matching existing FFmpeg build. Both resulting ffprobe programs reproduced all eight reference metadata rows byte for byte. No external FATE media was available. The official FATE host did not resolve over rsync or HTTPS in this environment.

## Recorded results

Six eight-second excerpts from three videos produced 48 distinct substitutions. The test measured those same edits on four versions of each clip. Every control and edited scan retained 192 frames.

| Version | Black | Donor | Control flags |
|---|---:|---:|---:|
| Normalized raw | 24/24 | 24/24 | 1 |
| H.264 CRF 18 | 24/24 | 24/24 | 1 |
| H.264 CRF 32 | 23/24 | 24/24 | 1 |
| H.264 CRF 44 | 23/24 | 24/24 | 1 |

The default filter found 190 of 192 planted occurrences. Both misses involved black replacements. At CRF 32 the entry and exit distances were 26 and 25 bits. At CRF 44 they were 31 and 34. In both cases the surrounding frames differed by nine bits, one over the default return limit of eight.

The four flags across 4,608 control frames all pointed to the same original frame. That frame also appeared in the edited results. No other unplanted events were reported. Its cause has not been independently classified.
