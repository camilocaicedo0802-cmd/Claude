#!/bin/bash
# usage: npscut.sh SRC NAME START DUR [cropfrac]  -> assets/vid/np_NAME.mp4 (1080p30, sin audio; recorta la franja de subtítulos)
src=$1; name=$2; s=$3; d=$4; k=${5:-0.76}
out=/home/user/fp/assets/vid/np_${name}.mp4
[ -f "$out" ] && exit 0
ffmpeg -v error -y -ss $s -i $src -t $d -an -vf "crop=trunc(iw*$k/2)*2:trunc(ih*$k/2)*2:(iw-trunc(iw*$k/2)*2)/2:0,scale=1920:1080:flags=lanczos,fps=30" -c:v libx264 -preset veryfast -crf 17 -pix_fmt yuv420p "$out" && echo "ok $out"
