#!/bin/bash
# SRC1 whole pipeline: lift -> check concepts vs real JS -> print Rust -> build (-D warnings) -> run Rust vs real JS -> clippy
# needs: node 24 + typescript (NODE_PATH below), cargo/clippy. ~35 minutes. CPU: Idle priority, 2 jobs.
export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules OMP_NUM_THREADS=2 TZ=UTC
cd C:/Users/ilver/Desktop/AI/src1
node ts/lift_all.ts > out/lift_all.log 2>&1
NIN=${NIN:-500} node ts/check.ts > out/check_all.log 2>&1
echo CHECKDONE >> out/check_all.log
bash run_rust.sh
cd rust
export RUSTFLAGS="-D warnings" CARGO_TARGET_DIR=C:/Users/ilver/Desktop/AI/src1/rust/target
cargo clippy --release --offline -j 2 --workspace --keep-going -- -D warnings > ../out/clippy.log 2>&1
echo CLIPPYDONE >> ../out/clippy.log
