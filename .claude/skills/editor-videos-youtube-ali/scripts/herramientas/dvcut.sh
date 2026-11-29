#!/bin/bash
# usage: dvcut.sh ID START DUR  -> assets/vid/dv_ID_START.mp4 (1080p30, no audio)
id=$1; s=$2; d=$3
out=/home/user/ls/assets/vid/dv_${id}_${s}.mp4
[ -f "$out" ] && exit 0
ffmpeg -v error -y -ss $s -i /home/user/ls/work/dv_raw/dv_${id}.mp4 -t $d -an -vf "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30" -c:v libx264 -preset veryfast -crf 18 -pix_fmt yuv420p "$out" && echo "ok $out"
