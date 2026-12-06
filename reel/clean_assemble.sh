#!/bin/bash
# Text-free clips for editing in-app -> out/clean/. Run from reel/ after the renders finish.
set -euo pipefail
C=media/videos/clean/1920p30; O=out/clean; mkdir -p $O
ENC="-c:v libx264 -crf 16 -preset slow -pix_fmt yuv420p -r 30 -movflags +faststart"
ffmpeg -v error -y -framerate 30 -i frames/transit/f_%04d.png $ENC $O/1_transit.mp4
ffmpeg -v error -y -framerate 30 -i frames/transit/f_%04d.png -i $C/CleanCurve.mov \
  -filter_complex "[0:v][1:v]overlay=0:0:shortest=1" $ENC $O/2_transit_with_curve.mp4
ffmpeg -v error -y -i $C/CleanDips.mp4 $ENC $O/3_real_dips_TIC141423461.mp4
ffmpeg -v error -y -framerate 30 -i frames/planet/f_%04d.png -vf scale=1080:1920:flags=lanczos $ENC $O/4_planet_impression.mp4
ffmpeg -v error -y -framerate 30 -i frames/tess/f_%04d.png -vf scale=1080:1920:flags=lanczos $ENC $O/5_tess_in_space.mp4
ffmpeg -v error -y -framerate 30 -i frames/flyby/f_%04d.png -vf scale=1080:1920:flags=lanczos $ENC $O/6_transit_to_planet_flyby.mp4
ffmpeg -v error -y -framerate 30 -i frames/tess_earth/f_%04d.png -vf scale=1080:1920:flags=lanczos $ENC $O/7_tess_earth_orbit.mp4
# TESS clip ends on the exact frame the fly-by starts on, so a short dissolve joins them into one shot
ffmpeg -v error -y -i $O/7_tess_earth_orbit.mp4 -i $O/6_transit_to_planet_flyby.mp4 \
  -filter_complex "[0:v][1:v]xfade=transition=fade:duration=0.3:offset=7.2,format=yuv420p" $ENC $O/8_tess_to_planet_flyby.mp4
for f in $O/*.mp4; do echo "$f $(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)s"; done
