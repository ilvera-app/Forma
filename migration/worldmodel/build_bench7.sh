#!/bin/bash
set -e
export PATH=/opt/lean/lean-4.36.0-linux/bin:$PATH
export LEAN_PATH=C:/Users/ilver/Desktop/AI/work
cd C:/Users/ilver/Desktop/AI/work
mkdir -p c
MODS="Kernel TmLang World3 Loose3 Outside3 M8 Bridge3 Obj3 Inst8 Plan3 DPlan3 InstPlanD Bench7"
for m in $MODS; do
  lean -o $m.olean -c c/$m.c $m.lean 2>&1 | grep -E "error" || true
done
OBJS=""
for m in $MODS; do OBJS="$OBJS c/$m.c"; done
leanc -O3 -o bench7 $OBJS
echo built
