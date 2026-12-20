#!/bin/sh
# Build the filter against a known FFmpeg release without installing it.
set -eu
base=$(CDPATH='' cd "$(dirname "$0")" && pwd)
version=9.0.1
archive=${FFMPEG_ARCHIVE:-"$base/source/ffmpeg-$version.tar.xz"}
case "$archive" in
    /*) ;;
    *) archive="$PWD/$archive" ;;
esac
sha=cf38e0e28c7e5605942c4a77755349b0145804a397af37eb1fb4c77cb237f635
if [ "$#" -gt 1 ] || { [ "$#" -eq 1 ] && [ "$1" != "--prepare-only" ]; }; then
    echo "Usage: sh build.sh [--prepare-only]" >&2
    exit 2
fi
if [ -n "${FFMPEG_ARCHIVE:-}" ] && [ ! -f "$archive" ]; then
    echo "Missing FFMPEG_ARCHIVE file: $archive" >&2
    exit 1
fi
verify_archive() {
    if command -v shasum >/dev/null 2>&1; then
        actual=$(shasum -a 256 < "$1" | awk '{print $1}')
    else
        actual=$(sha256sum < "$1" | awk '{print $1}')
    fi
    if [ "$actual" != "$sha" ]; then
        echo "FFmpeg $version SHA-256 check failed for $1" >&2
        exit 1
    fi
}
if [ ! -f "$archive" ]; then
    temp=$(mktemp "$base/source/.ffmpeg.XXXXXX")
    trap 'rm -f "$temp"' EXIT
    curl --fail --location --proto '=https' --proto-redir '=https' --retry 2 \
        "https://ffmpeg.org/releases/ffmpeg-$version.tar.xz" -o "$temp"
    verify_archive "$temp"
    mv "$temp" "$archive"
    trap - EXIT
fi
verify_archive "$archive"
build=$(mktemp -d "$base/build.XXXXXX")
printf 'Verified FFmpeg %s. Build directory %s\n' "$version" "$build"
tar -xJf "$archive" -C "$build"
cd "$build/ffmpeg-$version"
patch -p1 < "$base/source/roguedetect.patch"
# The top-level C file is authoritative for local edits.
cp "$base/vf_roguedetect.c" libavfilter/vf_roguedetect.c
if [ "${1:-}" = --prepare-only ]; then
    exit 0
fi
case "$(uname -s)" in
    Darwin) extra_libs=-liconv ;;
    *) extra_libs='' ;;
esac
./configure --disable-autodetect --enable-static --disable-shared --disable-debug \
    --disable-doc --disable-ffplay --disable-libopencv --enable-zlib --enable-bzlib \
    --enable-iconv --cc="${CC:-cc}" --extra-version=rogue1
if [ -n "$extra_libs" ]; then
    make -j"${JOBS:-6}" EXTRALIBS="$extra_libs" ffmpeg
else
    make -j"${JOBS:-6}" ffmpeg
fi
./ffmpeg -hide_banner -filters 2>&1 | grep -w roguedetect
cp ffmpeg "$build/ffmpeg-rogue"
mv -f "$build/ffmpeg-rogue" "$base/ffmpeg-rogue"
"$base/ffmpeg-rogue" -hide_banner -h filter=roguedetect
printf 'Built %s/ffmpeg-rogue\n' "$base"
