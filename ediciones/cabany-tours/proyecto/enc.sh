#!/bin/bash
# muxes rendered frames + mix
cd "$(dirname "$0")/.."; mkdir -p final; declare -A F=([G]=cabany_tours_general [V]=cabany_tour_volcan_baru [R]=cabany_tour_river_tubing [A]=cabany_tour_aguas_calientes)
for k in "$@"; do ffmpeg -v error -y -framerate 30 -i out/$k/%05d.jpg -i mix/$k.wav -c:v libx264 -preset slow -crf 20 -maxrate 10M -bufsize 16M -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -ar 48000 -movflags +faststart -shortest final/${F[$k]}.mp4 && ls -la final/${F[$k]}.mp4; done
