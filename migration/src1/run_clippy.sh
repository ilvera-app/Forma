#!/bin/bash
cd C:/Users/ilver/Desktop/AI/src1/rust
export RUSTFLAGS="-D warnings" CARGO_TARGET_DIR=C:/Users/ilver/Desktop/AI/src1/rust/target
cargo clippy --release --offline -j 2 --workspace --keep-going -- -D warnings > ../out/clippy.log 2>&1
echo CLIPPYDONE >> ../out/clippy.log
