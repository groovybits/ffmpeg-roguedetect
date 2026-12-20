# Installation

RogueDetect is compiled into FFmpeg's `libavfilter`. A stock FFmpeg binary cannot load this C file directly with `-vf`. Use the patched executable shown below.

## Build on Apple Silicon

The tested build uses FFmpeg 9.0.1, Apple Clang, Make, patch, tar with XZ support, curl and shasum. On macOS the Xcode command line tools provide the compiler and build tools. The native filter needs neither OpenCV nor NDI.

```sh
git clone https://github.com/groovybits/ffmpeg-roguedetect.git
cd ffmpeg-roguedetect
sh build.sh
./ffmpeg-rogue -hide_banner -h filter=roguedetect
```

The help screen should list six options. The build places `ffmpeg-rogue` in the project directory and keeps the working tree under `build.*`. A repeated build replaces the project-local executable. There is no system installation step. Set `JOBS=4 sh build.sh` to limit parallel compilation.

The build uses FFmpeg's native decoders and omits optional third-party encoders. Software that embeds its own FFmpeg libraries needs its own patched build.

## Run without any sample downloads

```sh
./ffmpeg-rogue -hide_banner -nostats -f lavfi \
  -i 'testsrc2=size=640x360:rate=30:duration=3' \
  -vf "hflip=enable='eq(n,45)',roguedetect" -an -f null -
```

The horizontal flip at frame 45 produces a candidate at 1.5 seconds. This command generates pictures in memory.

## Reproduce the longer demonstration

The fixture generator uses a separate FFmpeg installation with libx264 and ffprobe. Run it from the project root. It replaces the three generated clips in `fixtures/`.

```sh
sh fixtures/make-fixtures.sh
./ffmpeg-rogue -hide_banner -nostats -i fixtures/delivery.mp4 \
  -an -vf roguedetect=pair=6 -f null -
```

Look for event starts at 45, 135, 180, 225 and 315. Frame 45 is intentional.

## Offline and custom builds

For an offline build set `FFMPEG_ARCHIVE` to the local [FFmpeg 9.0.1 source archive](https://ffmpeg.org/releases/ffmpeg-9.0.1.tar.xz). The build checks SHA-256 before extraction.

```sh
FFMPEG_ARCHIVE="$HOME/Downloads/ffmpeg-9.0.1.tar.xz" sh build.sh
```

Use `sh build.sh --prepare-only` to extract and patch a fresh tree without compiling. Change into the printed directory's `ffmpeg-9.0.1` subdirectory and configure it with your own flags. If filters are disabled by default, enable `roguedetect` explicitly.

For a pristine FFmpeg 9.0.1 checkout, apply the project's `source/roguedetect.patch` with `patch -p1` from the FFmpeg source root before configuring. The patch includes the C file. The build script copies the top-level C file over that copy so local edits take effect. Other FFmpeg versions may need adjustments to private filter APIs.

---

[Guide home](Home.md) · [Usage](Usage.md)
