#!/bin/bash
# generate crates from the lifted graph, build (rustc -D warnings), run every crate on the recorded cases from the real JS
export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules
cd C:/Users/ilver/Desktop/AI/src1
node ts/gen_rust.ts > out/gen_rust.log 2>&1
cd rust
export RUSTFLAGS="-D warnings" CARGO_TARGET_DIR=C:/Users/ilver/Desktop/AI/src1/rust/target
cargo build --release --offline -j 2 --workspace --keep-going > ../out/cargo_build.log 2>&1
: > ../out/rust_results.txt
for f in ../out/print_*.json; do
  lib=$(basename $f .json); lib=${lib#print_}
  crate=$(python -c "import json;print(json.load(open('$f'))['crate'])")
  exe=target/release/${crate}_check.exe
  if [ -f $exe ]; then timeout 600 $exe ../out/cases_$lib.json 2>&1 | sed "s/^RESULT/RESULT\t$lib/" >> ../out/rust_results.txt; else echo "NOEXE	$lib" >> ../out/rust_results.txt; fi
done
echo RUSTDONE >> ../out/rust_results.txt
