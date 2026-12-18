#!/bin/bash
# FINAL RUN for lang2: every test in PASS_LINES.md, in order.  bash run_all.sh > FINAL_RUN.txt 2>&1
cd "$(dirname "$0")"; source env.sh; set -e
rm -rf out; mkdir -p out/slice out/hand out/naive out/random
echo "== 1 relift old slice"; node relift_slice.js out/slice.json | tail -1
echo "== 2 old slice printers"; node print.js out/slice.json out/slice; node run_diff.js out/slice.json out/slice 2000
echo "== 3 old slice independent Python check"; node py_check.js out/slice.json out/pyc_slice 3000
echo "== 4 hand tests lift"; node lift_file.js tests/hand.ts out/hand.json; node lift_file.js tests/hand.ts out/hand_old.json ../model/liftlib.js | head -1
echo "== 5 must-refuse tests"; node lift_file.js tests/cant.ts out/cant.json
echo "== 6 hand tests printers"; node print.js out/hand.json out/hand; node run_diff.js out/hand.json out/hand 20000
echo "== 7 hand tests independent Python check"; node py_check.js out/hand.json out/pyc_hand 5000
echo "== 8 move list"; "$PYTHON" test_moves.py out/hand.json out/slice.json --random 500 out/random.json
echo "== 9 random legal objects"; node print.js out/random.json out/random; node run_diff.js out/random.json out/random 1000; node py_check.js out/random.json out/pyc_random 1000
echo "== 10 control: naive printers (must fail)"; NAIVE=1 node print.js out/hand.json out/naive; PERFN=1 node run_diff.js out/hand.json out/naive 2000
echo "== 11 control: naive Python helpers one at a time (must fail)"
for n in round round2 ceil trunc floor sign sqrt max min abs; do echo "-- naive $n"; PYPRINT_NAIVE=$n node py_check.js out/hand.json out/pyc_naive 1000 | grep "Python (pyprint"; done
echo "== 12 call mutants"; node mutate_calls.js out/hand.json out/mut_hand
echo "== 13 counterexample"; node -e "const o=n=>{const r=Math.round(Math.sqrt(n));return r*r===n}; const m=n=>Math.trunc(Math.sqrt(n))*Math.round(Math.sqrt(n))===n; console.log('n=1600000040000000 original', o(1600000040000000), 'mutant', m(1600000040000000))"
echo "== 14 old general mutants: old script vs lang2 copy"; (cd ../slice && node mutate.js | sed -n '1p;$p'); node mutate.js out/slice.json | sed -n '1p;$p'
echo "== 15 coverage"; node coverage_count.js
echo "== 16 v1 chain copy, unchanged model"; "$PYTHON" v1_apply.py tests/demo.ts ../model/ckpt2_v2d.pkl py 8 | tail -5
echo "== 17 audit"; (cd ../worldmodel && "$PYTHON" audit.py 2>&1 | tail -3)
echo "== END"
