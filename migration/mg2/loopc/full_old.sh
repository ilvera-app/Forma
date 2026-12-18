#!/bin/bash
# usage: full.sh TAG STEP [extra env via caller]  best stack
cd /c/Users/ilver/Desktop/AI/f1/loopc
export CEXROUND=2 EDGELATE=3 SGN0=1 DECMEMO=${DECMEMO-1}
bash go_old.sh $1 $2
