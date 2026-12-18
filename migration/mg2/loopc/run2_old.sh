#!/bin/bash
# usage: run.sh TAG SET STEP LIMIT [env...]   (e111 profile runs; DEC on)
cd /c/Users/ilver/Desktop/AI/f1/loopc
export OMP_NUM_THREADS=2 MKL_NUM_THREADS=2 OPENBLAS_NUM_THREADS=2 NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules PYTHONIOENCODING=utf8
export ORMEMO=${ORMEMO:-0}; export POOLCACHE=${POOLCACHE:-0}; export E111_TAG=$1 STEP=$3 DEC_MAX=${DECMAX:-30} DEC_NET=${DECNET:-C:/Users/ilver/Desktop/AI/gpu2/runs/long_m3_D3.pt} G2DATA=C:/Users/ilver/Desktop/AI/gpu/data
PY=C:/Users/ilver/AppData/Local/Programs/Python/Python312/python.exe
M=C:/Users/ilver/Desktop/AI/model/m16c
export PYTHONPATH="C:/Users/ilver/Desktop/AI/f1/loopc;C:/Users/ilver/Desktop/AI/gpu2/lib;$M;C:/Users/ilver/Desktop/AI/model/m10;C:/Users/ilver/Desktop/AI/model/m16"
[ "$5" = "nodec" ] && unset DEC_NET
rm -f out/$1.jsonl
powershell -NoProfile -Command "(Get-Process -Id \$PID).PriorityClass='Idle'; \$null" >/dev/null 2>&1
$PY -u run14.py $2 ${SHARD:-0} ${NSH:-1} out/$1.jsonl $4 > out/$1.log 2>&1
