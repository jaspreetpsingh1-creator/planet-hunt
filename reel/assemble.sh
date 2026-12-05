#!/bin/bash
# Assemble the reel: Intro, Funnel, Blender transit + light-curve overlay, Fold, LongPeriod -> reel/out/reel.mp4
# Run from reel/ after rendering transit frames (${FRAMES:-frames/transit}/f_####.png) and the Manim scenes.
set -euo pipefail
M=media/videos/scenes/1920p30
mkdir -p out
N=$(ls ${FRAMES:-frames/transit}/f_*.png | wc -l)
D=$(python3 -c "print(round($N/30,3))")
FO=$(python3 -c "print(max($N/30-0.5,0))")
# transit plate with the light-curve overlay composited on top
ffmpeg -v error -y -framerate 30 -i ${FRAMES:-frames/transit}/f_%04d.png -i $M/TransitOverlay.mov \
  -filter_complex "[0:v]format=yuv420p[bg];[1:v]trim=0:$D,setpts=PTS-STARTPTS[ov];[bg][ov]overlay=0:0:shortest=1,fade=t=in:st=0:d=0.4,fade=t=out:st=$FO:d=0.5,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -crf 17 -preset slow -r 30 out/transit.mp4
ffmpeg -v error -y -i $M/Intro.mp4 -i $M/Funnel.mp4 -i out/transit.mp4 -i $M/Fold.mp4 -i $M/LongPeriod.mp4 \
  -filter_complex "[0:v][1:v][2:v][3:v][4:v]concat=n=5:v=1:a=0,format=yuv420p[v]" \
  -map "[v]" -c:v libx264 -crf 18 -preset slow -r 30 -movflags +faststart out/reel.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out/reel.mp4
