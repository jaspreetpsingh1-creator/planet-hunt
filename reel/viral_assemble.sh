#!/bin/bash
# Assemble the ~22 s viral cut -> out/viral.mp4. Run from reel/.
#   FRAMES : transit frame folder (default frames/transit, 300 frames)
#   PLANET : planet frame folder (default frames/planet, 120 frames f_0001..f_0120)
set -euo pipefail
FR=${FRAMES:-frames/transit}; PL=${PLANET:-frames/planet}; V=media/videos/viral/1920p30; T=out/viral_tmp
mkdir -p $T
ENC="-c:v libx264 -crf 17 -preset medium -pix_fmt yuv420p -r 30"
# footage + transparent caption track:  seg OUT  FRAMEDIR  START  NFRAMES  CAPTION.mov
seg () {
  ffmpeg -v error -y -framerate 30 -start_number $3 -i $2/f_%04d.png -i $5 -filter_complex \
    "[0:v]trim=end_frame=$4,scale=1080:1920:flags=lanczos,setsar=1[bg];[1:v]trim=end_frame=$4,setpts=PTS-STARTPTS[c];[bg][c]overlay=0:0:eof_action=pass[v]" \
    -map "[v]" -frames:v $4 $ENC $T/$1.mp4
}
# full-frame Manim clip forced to an exact length:  fit OUT IN SECONDS
fit () { ffmpeg -v error -y -i $2 -vf "tpad=stop_mode=clone:stop_duration=2,trim=duration=$3,setsar=1" $ENC $T/$1.mp4; }
seg 1 $FR 121 75 $V/CapA.mov
seg 2 $FR 196 60 $V/CapB.mov
fit 3 $V/Numbers.mp4 4.0
seg 4 $FR 1 120 $V/CapD.mov
fit 5 $V/ThreeDips.mp4 3.5
seg 6 $PL 1 120 $V/CapF.mov
fit 7 $V/End.mp4 2.5
printf "file '%s'\n" 1.mp4 2.mp4 3.mp4 4.mp4 5.mp4 6.mp4 7.mp4 > $T/list.txt
ffmpeg -v error -y -f concat -safe 0 -i $T/list.txt -c copy -movflags +faststart out/viral.mp4
ffprobe -v error -show_entries format=duration -of csv=p=0 out/viral.mp4
