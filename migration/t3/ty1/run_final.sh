#!/bin/bash
# T3 FINAL: (1) typed run, (2) with the coordinator's new checks, (3) cp1 replay judge, (4) cp1 gate. One process at a time.
cd "$(dirname "$0")"; export OMP_NUM_THREADS=2 TZ=UTC NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules PYTHONIOENCODING=utf8
node run.mjs 200 > out/run_final_base.log 2>&1
cp out/results.json out/results_final_base.json
ONLY_PASSED=1 NEWCHECKS=1 node run.mjs 200 > out/run_final_newchecks.log 2>&1
node ../gate/judge.mjs > ../gate/out/judge_final.log 2>&1
(cd ../gate && py -I gate_t3.py > out/gate_final.log 2>&1)
echo FINALDONE >> out/run_final_newchecks.log
