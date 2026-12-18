#!/bin/bash
# FINAL typed runs, one after the other (1 process at a time): (1) the ty1 checks as before, (2) with the coordinator's new checks.
cd "$(dirname "$0")"; export OMP_NUM_THREADS=2 TZ=UTC NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules
node run.mjs 200 > out/run_final_base.log 2>&1
ONLY_PASSED=1 NEWCHECKS=1 node run.mjs 200 > out/run_final_newchecks.log 2>&1
echo FINALDONE >> out/run_final_newchecks.log
