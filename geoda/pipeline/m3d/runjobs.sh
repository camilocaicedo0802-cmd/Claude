#!/bin/bash
# uso: runjobs.sh <dir_salida> [archivo_jobs]  (líneas 'nombre duración', con jobs/<nombre>.json; 3 en paralelo) -> m3_<nombre>.mp4
OUT=$1; JOBS=${2:-jobs.txt}; mkdir -p "$OUT"; cd "$(dirname "$0")"
cat "$JOBS" | xargs -P 3 -L 1 bash -c 'node render.js scene.html "'"$OUT"'/m3_$0.mp4" $1 jobs/$0.json 2>&1 | tail -1'
