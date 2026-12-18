#!/bin/bash
# PR5 regression: reprint every typed-pass function with the CURRENT printer in a copy dir (t4/ty1_pr5chk) and compare to pr5/base_rust (before PR5)
cd /c/Users/ilver/Desktop/AI/t4/ty1_pr5chk
export OMP_NUM_THREADS=2 TZ=UTC NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules
ONLY_PASSED=1 node run.mjs 200 --noclippy > ../../pr5/out/regress_run.log 2>&1
cd /c/Users/ilver/Desktop/AI
for f in pr5/base_rust/*.rs; do b=$(basename $f); if [ -f t4/ty1_pr5chk/out/rust/$b ]; then cmp -s $f t4/ty1_pr5chk/out/rust/$b && echo "SAME $b" || echo "CHANGED $b"; else echo "MISSING $b"; fi; done > pr5/out/regress.txt
echo REGDONE >> pr5/out/regress.txt
