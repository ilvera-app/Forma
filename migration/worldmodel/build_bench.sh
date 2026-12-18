#!/bin/bash
# build the native checker + test program: every module is compiled from Lean to C, then to a program
set -e
export PATH=/opt/lean/lean-4.36.0-linux/bin:$PATH
export LEAN_PATH=C:/Users/ilver/Desktop/AI/work
cd C:/Users/ilver/Desktop/AI/work
mkdir -p c
for m in Kernel Arith Bench; do
  lean -o $m.olean -c c/$m.c $m.lean
done
leanc -O3 -o bench c/Kernel.c c/Arith.c c/Bench.c
echo built
