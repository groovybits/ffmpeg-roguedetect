# Visual review

For each event, inspect the frame before the reported start and the frame immediately after the interval. In the generated `delivery.mp4`, the event at six seconds starts at frame 180 and lasts two frames.

## See the interruption in context

![Frames 179 through 182. Two test patterns interrupt a moving fractal.](images/RogueSequence.png)

| Frame | Picture | Hash distance from previous frame |
|---:|---|---:|
| 179 | Fractal before the interruption | — |
| 180 | Copy of master frame 69 | 24 bits |
| 181 | Copy of master frame 70 | 3 bits |
| 182 | Fractal resumes | 31 bits |

Frames 179 and 182 differ by four bits, within the default `match=8`. The two interior frames differ by three bits. The scan below uses `pair=6`, so it reports the pair.

Recreate the four-frame strip from the project root.

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 \
  -vf "roguedetect=pair=6,select='between(n,179,182)',scale=320:180,tile=4x1:padding=6:color=white" \
  -frames:v 1 -update 1 RogueSequence.png
```

For another event, use the inclusive range from `start - 1` through `start + length`. Change the tile width to three frames for a single-frame event. Keep the same input and upstream filters so the indices still refer to the same pictures.

## Make a contact sheet

![The five event starts in time order. The fourth panel is a black frame.](images/RogueFrames.png)

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 \
  -vf 'roguedetect=pair=6,metadata=mode=select:key=lavfi.roguedetect.length,scale=320:180,tile=5x1:padding=4' \
  -frames:v 1 -update 1 RogueFrames.png
```

The contact sheet shows the first frame of each event. In order, the panels show the deliberate insert at 45, an earlier frame at 135, the first of two inserted frames at 180, black at 225 and a mirrored picture at 315. These descriptions come from the fixture generator. The detector reports timing and hash distances.

For a longer recording, save each event start separately in a new directory.

```sh
mkdir review && ./ffmpeg-rogue -v error -i fixtures/delivery.mp4 \
  -vf 'roguedetect=pair=6,metadata=mode=select:key=lavfi.roguedetect.length' \
  -fps_mode vfr review/event-%04d.png
```

The filenames count events in order. Use the metadata report to recover their source positions. The exported images contain frames from the recording.

---

[Guide home](Home.md) · [Metadata and reports](Metadata-and-reports.md) · [How it works](How-it-works.md)
