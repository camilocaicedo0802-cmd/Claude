#!/bin/bash
# renders the reels one after another with 4 workers
cd "$(dirname "$0")"; export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for k in "$@"; do for j in 0 1 2 3; do python3 reels.py $k $j 4 ../out/$k > ../out_$k.$j.log 2>&1 & done; wait; echo "$k done $(ls ../out/$k | grep -vc tmp)"; done
