#!/bin/bash
# PR3: rerun the t4 type step for functions matching FILTER, merge into t4/ty1/out/results.json, rejudge the library (t4 judge), merge.
# usage: bash pr3/tools/t4merge.sh FILTER LIB
set -e
AI=/c/Users/ilver/Desktop/AI
export OMP_NUM_THREADS=2 TZ=UTC NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules PYTHONIOENCODING=utf8
cd $AI/t4/ty1
node run.mjs 200 "$1" 2>&1 | grep -v "^\[\]$" | tail -8
python - <<PY
import json
R=json.load(open('out/results.json',encoding='utf8')); P=json.load(open('out/results_partial.json',encoding='utf8'))
idx={r['key']:i for i,r in enumerate(R)}
for p in P:
    if p['key'] in idx: R[idx[p['key']]]=p
    else: R.append(p)
    print('merged',p['key'],p['status'],p.get('reason',''),p.get('params'),p.get('ret'))
json.dump(R,open('out/results.json','w',encoding='utf8'),indent=1)
PY
cd $AI/t4/gate
node judge.mjs "$2" > out/judge_pr3_$2.log 2>&1 || true
python - <<PY
import json
A=json.load(open('out/rejudge_ty1.json',encoding='utf8')); B=json.load(open('out/rejudge_ty1_$2.json',encoding='utf8'))
for k,v in B.items():
    if k.startswith('$2/'): A[k]=v
json.dump(A,open('out/rejudge_ty1.json','w',encoding='utf8'),indent=1)
for p in json.load(open('C:/Users/ilver/Desktop/AI/t4/ty1/out/results_partial.json',encoding='utf8')):
    v=A.get(p['key']); print('judge',p['key'], v and {k:v.get(k) for k in ('n','bad')})
PY
