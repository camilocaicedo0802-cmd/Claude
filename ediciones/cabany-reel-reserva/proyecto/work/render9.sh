#!/bin/bash
cd $(dirname $0)
. $VENV/bin/activate
OUT=$1; N=${2:-4}
for k in $(seq 0 $((N-1))); do python3 -c "import reel9; reel9.render_worker($k, $N, '$OUT')" & done
wait
