#!/bin/bash
# SCORE 1 re-run (plain translator): build every crate (-D warnings) and run it on the recorded real-JS cases. TZ=UTC.
export TZ=UTC OMP_NUM_THREADS=2
cd "$(dirname "$0")/rust"
export RUSTFLAGS="-D warnings" CARGO_TARGET_DIR=$(cd ../.. && pwd)/target
cargo build --release --offline -j 1 --workspace --keep-going > ../out/cargo_build.log 2>&1
: > ../out/rust_results.txt
for f in ../out/print_*.json; do
  lib=$(basename $f .json); lib=${lib#print_}
  crate=$(python -c "import json;print(json.load(open('$f'))['crate'])")
  exe=$CARGO_TARGET_DIR/release/${crate}_check.exe
  if [ -f $exe ]; then timeout 600 $exe ../out/cases_$lib.json 2>&1 | sed "s/^RESULT/RESULT\t$lib/" >> ../out/rust_results.txt; else echo "NOEXE	$lib" >> ../out/rust_results.txt; fi
done
echo RUSTDONE >> ../out/rust_results.txt
