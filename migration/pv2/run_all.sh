#!/bin/bash
# usage: run_all.sh BOUND BUDGET [ORDER seq|rev]  -> data/out/all_<i>.json for every function (1 worker; start 2 for 2 processes)
cd /c/Users/ilver/Desktop/AI/sx1
BOUND=$1; BUDGET=$2; ORDER=${3:-seq}
if [ "$ORDER" = "rev" ]; then LIST=$(seq 180 -1 0); else LIST=$(seq 0 180); fi
for i in $LIST; do
  [ -f data/out/all_$i.json ] && continue
  OMP_NUM_THREADS=2 timeout $((BUDGET+120)) python prove.py $i all $BOUND $BUDGET > /dev/null 2>&1 || echo timeout $i >> data/all.timeouts
done
echo done-$ORDER >> data/all.done
