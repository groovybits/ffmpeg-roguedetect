#!/bin/sh
set -eu
ff=${1:-./ffmpeg-rogue}
for size in 1920x1080 3840x2160; do
    for vf in null roguedetect; do
        echo "$size 60 fps / $vf"
        "$ff" -nostdin -nostats -hide_banner -benchmark -f lavfi -i "testsrc2=size=${size}:rate=60:duration=5" -filter_threads 1 -vf "$vf" -an -f null - 2>&1 | grep -E 'frame=.*speed=|bench: utime'
    done
done
