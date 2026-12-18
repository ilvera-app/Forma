#!/bin/bash
# PR3 hand plants: bash hand.sh LIB NAME TYPES_JSON RET plantname...   (files pr3/hand/<plantname>.rs) -> pr3/out/hand.log
AI=/c/Users/ilver/Desktop/AI; LIB=$1; NM=$2; TY=$3; RET=$4; shift 4
for P in "$@"; do
  R=$(cd $AI && INV_SECS=900 EQ_TOTAL=300 OMP_NUM_THREADS=2 timeout 2400 python e2e/pv_glue.py one 4 $LIB $NM C:/Users/ilver/Desktop/AI/pr3/hand/$P.rs "$TY" "$RET" 2>&1 | grep P2RESULT | cut -c1-300)
  echo "$LIB/$NM $P $R" >> $AI/pr3/out/hand.log
  taskkill //F //IM "one_*" > /dev/null 2>&1
done
