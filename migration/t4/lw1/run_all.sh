#!/bin/bash
# LW1 full re-run (about 25 minutes; at most 2 node processes). From the AI folder:  bash lw1/run_all.sh
export OMP_NUM_THREADS=2
cd "$(dirname "$0")/ts"
node ../census/census.mjs                 # census of constructs -> out/census.json
node run_cases.mjs 400                    # 128 construct cases vs node -> out/cases.json
node mutants.mjs                          # negative control -> out/mutants.json
node run_funcs.mjs 400                    # 181 benchmark functions: lift -> LW1 -> vs node -> out/funcs.json
node rust_run.mjs 250                     # typed subset -> Rust -> rustc -> vs node -> out/rust_results.json
node ../census/coverage.mjs               # tables -> out/CENSUS.md, out/coverage.json
