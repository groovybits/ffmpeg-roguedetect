#!/bin/sh
# Rebuild deterministic sample timelines. Requires ffmpeg with libx264 and ffprobe.
# Run only in a scratch directory. The three named fixture files are replaced.
set -eu
cd "$(dirname "$0")"
enc() {
    crf=$1
    path=$2
    shift 2
    ffmpeg -hide_banner -loglevel error -nostdin -y "$@" -an -map_metadata -1 \
        -c:v libx264 -pix_fmt yuv420p -crf "$crf" -preset medium -g 60 \
        -r 30 -fps_mode cfr -frames:v 360 -movflags +faststart "$path"
}

# Frame indices start at zero. The frame at 45 is a deliberate one-frame shot.
# Normal hard cuts at 90 and 270 are present on the approved timeline.
enc 19 master.mp4 \
    -f lavfi -i 'testsrc=s=640x360:r=30:d=3,format=yuv420p,scroll=h=0.010:v=0.004' \
    -f lavfi -i 'smptehdbars=s=640x360:r=30:d=1' \
    -f lavfi -i 'mandelbrot=s=640x360:r=30:maxiter=90:end_pts=180:end_scale=0.13,trim=end_frame=180,format=yuv420p' \
    -f lavfi -i 'testsrc2=s=640x360:r=30:d=3' \
    -filter_complex '
      [0:v]split=2[card1][card2];
      [card1]trim=end_frame=45,setpts=PTS-STARTPTS[s0];
      [1:v]trim=end_frame=1,setpts=PTS-STARTPTS[s1];
      [card2]trim=start_frame=46,setpts=PTS-STARTPTS[s2];
      [s0][s1][s2][2:v][3:v]concat=n=5:v=1:a=0,settb=1/30,setpts=N[out]' \
    -map '[out]'

# Replace only the designated pictures. The output duration never changes.
# 135 <- 19. 180 and 181 <- 69 and 70. 225 black. 270 <- 58. 315 mirrored.
enc 25 delivery.mp4 -i master.mp4 -f lavfi -i 'color=c=black:s=640x360:r=30:d=1' \
    -filter_complex '
      [0:v]split=10[a][b][c][d][e][f][g][h][i][j];
      [a]trim=end_frame=135,setpts=PTS-STARTPTS[t0];
      [b]trim=start_frame=19:end_frame=20,setpts=PTS-STARTPTS[t1];
      [c]trim=start_frame=136:end_frame=180,setpts=PTS-STARTPTS[t2];
      [d]trim=start_frame=69:end_frame=71,setpts=PTS-STARTPTS[t3];
      [e]trim=start_frame=182:end_frame=225,setpts=PTS-STARTPTS[t4];
      [1:v]trim=end_frame=1,setpts=PTS-STARTPTS[t5];
      [f]trim=start_frame=226:end_frame=270,setpts=PTS-STARTPTS[t6];
      [g]trim=start_frame=58:end_frame=59,setpts=PTS-STARTPTS[t7];
      [h]trim=start_frame=271:end_frame=315,setpts=PTS-STARTPTS[t8];
      [i]trim=start_frame=315:end_frame=316,hflip,setpts=PTS-STARTPTS[t9];
      [j]trim=start_frame=316,setpts=PTS-STARTPTS[t10];
      [t0][t1][t2][t3][t4][t5][t6][t7][t8][t9][t10]concat=n=11:v=1:a=0,settb=1/30,setpts=N[out]' \
    -map '[out]'
enc 25 redelivery.mp4 -i master.mp4 -map 0:v:0
for file in master.mp4 delivery.mp4 redelivery.mp4; do
    info=$(ffprobe -v error -select_streams v:0 -count_frames \
       -show_entries stream=width,height,r_frame_rate,avg_frame_rate,nb_read_frames \
       -of csv=p=0 "$file")
    printf '%s  %s\n' "$file" "$info"
    test "$info" = "640,360,30/1,30/1,360"
done
