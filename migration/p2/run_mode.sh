#!/bin/bash
# usage: run_mode.sh MODE BOUND BUDGET  (runs prove.py over all 181 functions, 2 at a time; skips finished ones)
cd /c/Users/ilver/Desktop/AI/sx1
MODE=$1; BOUND=$2; BUDGET=$3
rm -f data/${MODE}.done
seq 0 180 | xargs -P 2 -I{} sh -c "[ -f data/out/${MODE}_{}.json ] || OMP_NUM_THREADS=2 timeout $((BUDGET+250)) python prove.py {} $MODE $BOUND $BUDGET > /dev/null 2>&1 || echo timeout {} >> data/${MODE}.timeouts"
echo done > data/${MODE}.done
