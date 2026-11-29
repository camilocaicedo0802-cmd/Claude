#!/bin/bash
# uso: runjobs.sh <dir_salida>  (lee jobs.txt: escena duración; 3 en paralelo)
OUT=$1; mkdir -p "$OUT"; cd "$(dirname "$0")"
cat jobs.txt | xargs -P 3 -L 1 bash -c 'node render.js scene.html "'"$OUT"'/m3_$0.mp4" $1 jobs/$0.json 2>&1 | tail -1'
