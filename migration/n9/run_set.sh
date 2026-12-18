#!/bin/bash
# usage: run_set.sh NAME [glue]   runs 2 recheck workers, waits for both
AI=/c/Users/ilver/Desktop/AI; N=$1
export N9_GLUE=${2:-$AI/e2e/pv_glue.py}
cd $AI
date +%s > n9/out/$N.start
python n9/recheck_n9.py n9/out/$N.w0.jsonl 0 2 > n9/out/$N.w0.log 2>&1 &
python n9/recheck_n9.py n9/out/$N.w1.jsonl 1 2 > n9/out/$N.w1.log 2>&1 &
wait
date +%s > n9/out/$N.end
