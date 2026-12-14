#!/bin/bash
# Renders both formats of the tutorial: frames_h (1920x1080) and frames_v (1080x1920).
cd "$(dirname "$0")"
VENV=${VENV:-$HOME/venv}
. $VENV/bin/activate
for F in ${FORMATS:-h v}; do
  for k in 0 1 2 3; do
    FMT=$F python3 -c "import reel8; reel8.render_worker($k, 4, reel8.ROOT + '/frames_$F')" &
  done
  wait
  echo "done $F $(ls ../frames_$F | wc -l)"
done
