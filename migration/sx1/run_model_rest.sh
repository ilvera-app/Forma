#!/bin/bash
# usage: run_model_rest.sh BOUND BUDGET ORDER -> A-run + model check only (no variants) for functions that have no all_<i>.json yet
cd /c/Users/ilver/Desktop/AI/sx1
BOUND=$1; BUDGET=$2; ORDER=${3:-seq}
if [ "$ORDER" = "rev" ]; then LIST=$(seq 180 -1 0); else LIST=$(seq 0 180); fi
for i in $LIST; do
  [ -f data/out/all_$i.json ] && continue
  [ -f data/out/model_$i.json ] && continue
  OMP_NUM_THREADS=2 timeout $((BUDGET+60)) python prove.py $i model $BOUND $BUDGET > /dev/null 2>&1 || echo timeout $i >> data/model.timeouts
done
echo done-$ORDER >> data/model.done
