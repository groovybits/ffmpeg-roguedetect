# Visual review

Review the pictures immediately before and after a flagged interval. In the synthetic delivery, the event at six seconds starts at frame 180 and lasts two pictures.

## See the interruption in context

![Frames 179 through 182. Two test cards interrupt a moving fractal.](images/RogueSequence.png)

| Frame | Picture | Distance from previous frame |
|---:|---|---:|
| 179 | Fractal before the interruption | — |
| 180 | First unexpected test card | 24 bits |
| 181 | Second test card | 3 bits |
| 182 | Fractal resumes | 31 bits |

Frames 179 and 182 differ by just four bits. The large changes on entry and exit, followed by a close visual return, explain why `pair=6` catches this interruption.

Recreate the four-picture strip from the project root.

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 \
  -vf "roguedetect=pair=6,select='between(n,179,182)',scale=320:180,tile=4x1:padding=6:color=white" \
  -frames:v 1 -update 1 RogueSequence.png
```

For another incident, use the inclusive range from `start - 1` through `start + length`. Change the tile width to three pictures for a single-frame incident. Keep the same input and upstream filters so the frame index still matches.

## Make a contact sheet

![Five candidates in time order. The fourth panel is a black frame.](images/RogueFrames.png)

```sh
./ffmpeg-rogue -v error -i fixtures/delivery.mp4 \
  -vf 'roguedetect=pair=6,metadata=mode=select:key=lavfi.roguedetect.length,scale=320:180,tile=5x1:padding=4' \
  -frames:v 1 -update 1 RogueFrames.png
```

This command saves the first five event starts in one image. The first panel shows an intentional insert at frame 45. The others show a stale picture at 135, the start of the pair at 180, black at 225 and a mirrored picture at 315. These descriptions come from how the test clip was built. The filter identifies unusual changes without assigning a cause.

For a longer recording, save each event start separately in a new directory.

```sh
mkdir review && ./ffmpeg-rogue -v error -i fixtures/delivery.mp4 \
  -vf 'roguedetect=pair=6,metadata=mode=select:key=lavfi.roguedetect.length' \
  -fps_mode vfr review/event-%04d.png
```

The filenames count events in order. Use the metadata report to recover their source positions. The images contain actual footage, so check them before sharing.

---

[Guide home](Home.md) · [Metadata and reports](Metadata-and-reports.md) · [How it works](How-it-works.md)
