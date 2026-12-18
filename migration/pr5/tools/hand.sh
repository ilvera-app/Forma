#!/bin/bash
# PR5 hand plants: bash pr5/tools/hand.sh LIB NAME plant...  (files pr5/hand/<plant>.rs, prover layout) -> pr5/out/hand.log
AI=/c/Users/ilver/Desktop/AI; LIB=$1; NM=$2; shift 2
for P in "$@"; do
  R=$(cd $AI && TMO=2400 python pr5/tools/prove1.py $LIB $NM $AI/pr5/hand/$P.rs 2>&1 | grep P2RESULT | cut -c1-300)
  echo "$(date +%H:%M) $LIB/$NM $P $R" >> $AI/pr5/out/hand.log
done
