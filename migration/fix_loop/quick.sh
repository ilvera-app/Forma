#!/bin/sh
# QUICK SIGNAL: 10 fixed programs per size bucket (every 4th of the 40), one line per config. usage: sh quick.sh cfg1,cfg2,... [procs=4] [tag=_q]
# Uses the default time cap (MS=20000 per program). For a time-independent run add: BUDGET only: MS=100000000 sh quick.sh ...
cd "$(dirname "$0")"
export NODE_PATH=${NODE_PATH:-C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules}
QUICK=1 node par.ts "$1" b1,b2,b3,b4 "${2:-4}" 40 "${3:-_q}" 5
