#!/bin/bash
# NEW checks (traps, derived strings, harvested library tests, anti-cheat) on the functions that passed the base checks
cd "$(dirname "$0")"; export OMP_NUM_THREADS=2 TZ=UTC NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules
ONLY_PASSED=1 NEWCHECKS=1 node run.mjs 200 "" --noclippy > out/run_final_newchecks.log 2>&1
echo FINALDONE >> out/run_final_newchecks.log
