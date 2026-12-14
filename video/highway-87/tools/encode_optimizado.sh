#!/bin/bash
# Archivo único optimizado: 1080p H.264 High, 2 pasadas a 2400 kb/s (≈350 MB para 19 min), se abre en cualquier equipo.
# Por trozos de 90 s y reanudable (si se reinicia el contenedor, se vuelve a lanzar y sigue donde iba).
# usage: bash encode_optimizado.sh MAESTRO.mp4 SALIDA.mp4 CARPETA_TRABAJO
set -e
F="$(readlink -f "$1")"; O="$(readlink -f "$2")"; W="$3"
mkdir -p "$W/src" "$W/enc"; cd "$W"
if [ ! -f src/.done ]; then
  ffmpeg -v error -y -i "$F" -map 0:v -c copy -f segment -segment_time 90 -reset_timestamps 1 src/s_%03d.mp4
  touch src/.done
fi
enc_one() {
  s=$1; b=$(basename $s .mp4); [ -f enc/$b.mp4 ] && return 0
  X="-c:v libx264 -preset slow -b:v 2400k -maxrate 7M -bufsize 14M -pix_fmt yuv420p -threads 2 -fps_mode passthrough"
  # Una pasada 2 llegó a fallar (segfault, "Incomplete MB-tree stats file") y dejó un mp4 sin moov que se dio por bueno:
  # ahora se comprueba que el trozo tenga los mismos fotogramas que la fuente y, si no, se repite una vez.
  want=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 $s)
  for try in 1 2; do
    rm -f p_$b* enc/$b.tmp.mp4
    ffmpeg -v error -y -i $s $X -pass 1 -passlogfile p_$b -an -f null - || continue
    ffmpeg -v error -y -i $s $X -pass 2 -passlogfile p_$b -an enc/$b.tmp.mp4 || continue
    got=$(ffprobe -v error -select_streams v:0 -count_packets -show_entries stream=nb_read_packets -of csv=p=0 enc/$b.tmp.mp4 2>/dev/null || true)
    if [ "$got" = "$want" ]; then mv enc/$b.tmp.mp4 enc/$b.mp4; rm -f p_$b*; echo "trozo $b ok"; return 0; fi
    echo "trozo $b mal ($got de $want fotogramas), intento $try"
  done
  return 1
}
export -f enc_one
ls src/s_*.mp4 | xargs -P 2 -I{} bash -c 'enc_one {}' || { echo "FALLÓ un trozo"; exit 1; }
ls enc/s_*.mp4 | grep -v tmp | sed "s/^/file '/;s/$/'/" > list.txt
ffmpeg -v error -y -f concat -safe 0 -i list.txt -i "$F" -map 0:v -map 1:a -c copy -movflags +faststart "$O"
echo DONE
