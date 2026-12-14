#!/bin/bash
# SRC = carpeta con los videos originales (tomas complementarias de Drive + IMG_6294.MOV de la cabaña verde)
SRC=${SRC:-../../tomas}
ex() { name=$1; src=$2; ss=$3; d=$4
  for f in v h; do
    if [ $f = v ]; then WH=1080:1920; else WH=1920:1080; fi
    o=$(cd "$(dirname "$0")/.." && pwd)/clips_$f/$name; mkdir -p $o
    ffmpeg -v error -y -ss $ss -t $d -i "$src" -vf "fps=30,scale=$WH:force_original_aspect_ratio=increase:flags=lanczos,crop=$WH,setsar=1" -q:v 3 $o/%04d.jpg
  done; echo done $name; }
ex aerial $SRC/IMG_6347.MP4 1.0 4.0
ex aerial2 $SRC/IMG_6347.MP4 6.0 7.0
ex cabin $SRC/IMG_6294.MOV 0.5 3.0
ex hotel $SRC/IMG_4164.MOV 0.5 3.0
ex road $SRC/E678C9A3-8637-4C5D-AE01-4D35E584B367.MP4 2.0 4.0
ex mount $SRC/IMG_5982.MP4 1.0 3.0
ex pony $SRC/IMG_4158.MOV 2.0 3.0
ex fog $SRC/3656A1E1-F9DF-45C7-B8D0-567D0723E394.MP4 3.0 3.0
ex path $SRC/IMG_6295.MOV 5.0 4.0
ex trout $SRC/IMG_4136.MOV 2.0 4.0
ex bridge $SRC/IMG_6352.MP4 1.0 4.0
