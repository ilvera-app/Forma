#!/bin/bash
# usage: rerun.sh BOUND BUDGET ORDER  -> all-mode for the functions in data/rerun_list.txt that have no data/out/all_<i>.json yet
cd /c/Users/ilver/Desktop/AI/sx1
BOUND=$1; BUDGET=$2; ORDER=${3:-seq}
LIST=$(cat data/rerun_list.txt)
if [ "$ORDER" = "rev" ]; then LIST=$(echo $LIST | tr ' ' '\n' | sort -rn | tr '\n' ' '); fi
for i in $LIST; do
  [ -f data/out/all_$i.json ] && continue
  OMP_NUM_THREADS=2 timeout $((BUDGET+150)) python prove.py $i all $BOUND $BUDGET > /dev/null 2>&1 || echo timeout $i >> data/rerun.timeouts
done
echo done-$ORDER >> data/rerun.done
