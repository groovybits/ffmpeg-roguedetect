# Installation

RogueDetect is compiled into FFmpeg’s `libavfilter`. The `-vf` option selects a filter registered in the running build. An application that embeds its own FFmpeg libraries needs to build those libraries with the patch.

## Build on Apple Silicon

The recorded build used FFmpeg 9.0.1, Apple Clang, Make, patch, tar with XZ support, curl and shasum. The Xcode command line tools provide the compiler and build tools on macOS. The filter builds without OpenCV.

```sh
git clone https://github.com/groovybits/ffmpeg-roguedetect.git
cd ffmpeg-roguedetect
sh build.sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

The script checks the source archive’s SHA-256 digest, patches a fresh FFmpeg tree and writes `ffmpeg-rogue` in the project directory. The help output should list six options. The working tree stays under `build.*`. Each build replaces the project-local executable and leaves the system installation in place. To limit compilation to four jobs, use `JOBS=4 sh build.sh`.

## Check the build without downloading sample media

```sh
./ffmpeg-rogue -hide_banner -nostats -f lavfi \
  -i 'testsrc2=size=640x360:rate=30:duration=3' \
  -vf "hflip=enable='eq(n,45)',roguedetect" -an -f null -
```

This command generates three seconds of video in memory. At frame 45 it flips the picture horizontally for one frame. The filter reports a candidate at 1.5 seconds.

## Generate the delivery sample

The default build omits libx264. The fixture generator needs a separate `ffmpeg` with libx264 and `ffprobe` on PATH. Run the commands from the project root. The generator replaces `master.mp4`, `delivery.mp4` and `redelivery.mp4` under `fixtures/`.

```sh
sh fixtures/make-fixtures.sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -an -vf roguedetect=pair=6 -f null -
```

In the recorded run, the event starts were 45, 135, 180, 225 and 315. The insert at frame 45 was deliberate. The separate four-second `rogue.mp4` demo has its own timeline and is outside this generator.

## Offline and custom builds

For an offline build, set `FFMPEG_ARCHIVE` to a local copy of the [FFmpeg 9.0.1 source archive](https://ffmpeg.org/releases/ffmpeg-9.0.1.tar.xz). The same digest check runs before extraction.

```sh
FFMPEG_ARCHIVE="$HOME/Downloads/ffmpeg-9.0.1.tar.xz" sh build.sh
```

Use `sh build.sh --prepare-only` to extract and patch a fresh tree without compiling. Change into the printed directory’s `ffmpeg-9.0.1` subdirectory and configure it with your own flags. If filters are disabled by default, enable `roguedetect` explicitly.

For a pristine FFmpeg 9.0.1 checkout, apply `source/roguedetect.patch` with `patch -p1` from the FFmpeg source root before configuring. The patch includes the C file. The build script also copies the top-level C file into the tree so local edits take effect.

The separate [master patch](../source/roguedetect-master.patch) is an unsigned review draft for the specific FFmpeg revision in the [integration notes](../README.md#ffmpeg-integration). Apply only one patch per tree. Other revisions may require changes to FFmpeg’s private filter APIs.

---

[Guide home](Home.md) · [Usage](Usage.md)
