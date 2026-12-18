#!/bin/sh
# ty1 re-run (about 3 minutes, 1 process at a time, OMP_NUM_THREADS=2). Needs node, rustc, clippy-driver.
cd "$(dirname "$0")"
export OMP_NUM_THREADS=2
node obs.mjs 150            # 1. run the real library functions instrumented, record every call's argument types -> out/obs.json
node run.mjs 200            # 2. infer types, print typed Rust, rustc -D warnings, clippy -D warnings, compare with node -> out/results.json, out/rust/*.rs
node analyze.mjs            # 3. before/after tables -> out/analysis.txt
