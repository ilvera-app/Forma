#!/bin/bash
# PR4 hand plants: bash hand.sh LIB NAME TYPES_JSON RET plantname...   (files pr4/hand/<plantname>.rs) -> pr4/out/hand.log
AI=/c/Users/ilver/Desktop/AI; LIB=$1; NM=$2; TY=$3; RET=$4; shift 4
for P in "$@"; do
  R=$(cd $AI && INV_SECS=800 EQ_TOTAL=300 RUN_SECS=600 EQ_MS2=60000 OMP_NUM_THREADS=2 timeout 2400 python e2e/pv_glue.py one 4 $LIB $NM C:/Users/ilver/Desktop/AI/pr4/hand/$P.rs "$TY" "$RET" 2>&1 | grep P2RESULT | cut -c1-300)
  echo "$LIB/$NM $P $R" >> $AI/pr4/out/hand.log
done
