#!/bin/sh
# RS1 re-run (from the AI folder). Idle priority, 2 threads, one process at a time.
export OMP_NUM_THREADS=2 LW1_CAP=20000000
cd "$(dirname "$0")"
node ts/rule_tests.mjs        > out/rule_tests.log     # every expression rule on a value grid (189k points), plus a wrong-rule control
node ts/synth.mjs             > out/synth.log          # 21 synthetic checks: loops -> map/filter/some/every/fold, flatten, mutable->const, inline, merge
node ts/run_rs1.mjs 500       > out/run2.log           # the 181: restructure, merge, re-check vs node (N=500 inputs each), measure
node ts/pairs.mjs                                      # export orig + new target fns for the sx1 prover
(cd ../sx1 && PYTHONDONTWRITEBYTECODE=1 python -X utf8 ../rs1/sx_prove.py 480 25 > ../rs1/out/sx_run.log)   # z3 proofs via sx1 (read-only use)
