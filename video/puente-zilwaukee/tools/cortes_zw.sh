#!/bin/bash
# usage: cut1.sh SRC OUTNAME START DUR  -> assets/vid/OUTNAME.mp4 (1080p30, sin audio, cuadro completo)
src=$1; name=$2; s=$3; d=$4
out=/home/user/zw/assets/vid/${name}.mp4
[ -f "$out" ] && exit 0
ffmpeg -v error -y -ss $s -i $src -t $d -an -vf "scale=1920:1080:flags=lanczos,fps=30,format=yuv420p" -c:v libx264 -preset veryfast -crf 17 "$out" && echo "ok $name"
