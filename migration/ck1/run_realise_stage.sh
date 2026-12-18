#!/bin/bash
# stage 2: realiser (mg2 net + checker + exact repair), 2 processes. usage: run_realise_stage.sh TAG K HR
export OMP_NUM_THREADS=2 W2_VOCAB=C:/Users/ilver/Desktop/AI/w2/data/vocab/vocab_w2.json NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules PYTHONIOENCODING=utf8 TZ=UTC MAXRR=${MAXRR:-1}
cd C:/Users/ilver/Desktop/AI/ck1
L1=word-wrap,compare-versions,content-type,range-parser,parse-link-header,querystringify,tinyduration,fast-diff,minimist,strip-json-comments,shell-quote
L2=jsesc,color-diff,markdown-table,jsonpointer,ngeohash,suncalc,leb128,kind-of,percentile
LIBS=$L1 python -u run_mg2.py mg1 ${1}1 $2 $3 3 > out/realise_${1}1.log 2>&1 &
LIBS=$L2 python -u run_mg2.py mg1 ${1}2 $2 $3 3 > out/realise_${1}2.log 2>&1 &
wait
