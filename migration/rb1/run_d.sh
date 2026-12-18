#!/bin/bash
# stage 2b: bigger second pass only on items still open/refuted after pass b. usage: run_d.sh K HR
export OMP_NUM_THREADS=2 W2_VOCAB=C:/Users/ilver/Desktop/AI/w2/data/vocab/vocab_w2.json NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules PYTHONIOENCODING=utf8 TZ=UTC MAXRR=1 NOSKIP=1 ONLY_FROM=C:/Users/ilver/Desktop/AI/rb1/out/b_all.txt
cd C:/Users/ilver/Desktop/AI/rb1
L1=word-wrap,compare-versions,content-type,range-parser,parse-link-header,querystringify,tinyduration,fast-diff,minimist,strip-json-comments,shell-quote
L2=jsesc,color-diff,markdown-table,jsonpointer,ngeohash,suncalc,leb128,kind-of,percentile
LIBS=$L1 python -u run_mg2.py mg1 d1 $1 $2 7 > out/realise_d1.log 2>&1 &
LIBS=$L2 python -u run_mg2.py mg1 d2 $1 $2 7 > out/realise_d2.log 2>&1 &
wait
