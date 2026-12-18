#!/bin/bash
set -e
export PATH=/opt/lean/lean-4.36.0-linux/bin:$PATH
export LEAN_PATH=C:/Users/ilver/Desktop/AI/work
cd C:/Users/ilver/Desktop/AI/work
mkdir -p c
for m in Kernel WorldModel2 Loose M8 Bridge Bench2; do
  lean -o $m.olean -c c/$m.c $m.lean
done
leanc -O3 -o bench2 c/Kernel.c c/WorldModel2.c c/Loose.c c/M8.c c/Bridge.c c/Bench2.c
echo built
