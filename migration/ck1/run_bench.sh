#!/bin/bash
# RB1: THE REAL MIGRATION BENCHMARK. One command, whole pipeline (Windows, Git bash). ~1 hour with 2 processes, Idle-friendly, 2 threads.
# Needs: node 24 + typescript in tsmeasure/tools/node_modules, python + torch, cargo/clippy, mg2/runs/mg2_net.pt, net access ONLY for stage 0 (npm pack, no scripts).
# Every library is frozen in ck1/libs.json + BENCH.md. Result: ck1/out/score.json, ck1/out/table_final.json
export OMP_NUM_THREADS=2 W2_VOCAB=C:/Users/ilver/Desktop/AI/w2/data/vocab/vocab_w2.json NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules PYTHONIOENCODING=utf8 TZ=UTC
cd C:/Users/ilver/Desktop/AI/ck1; mkdir -p out/mg1 out/rust
# 0. fetch sources (only if missing); no install, nothing run
./fetch.sh $(python -c "import json;print(' '.join(l['name']+'@'+l['version'] for l in json.load(open('libs.json'))['libs']))")
# 1. READ: typed parameters, deps followed as black boxes, 250 ms limit per call, aimed probes -> tables out/mg1/items_<lib>.jsonl
for l in $(python -c "import json;print(' '.join(x['name'] for x in json.load(open('libs.json'))['libs']))"); do node ts/read.ts $l mg1 | head -1; done
# 2. REBUILD: mg2 net + realiser (checker with loops/Map/Set/recursion, exact repair), pass b (K=200) then pass d (K=300, only the unsolved), 2 processes
rm -f out/mg1/realise_*.jsonl out/mg1/pg_*.jsonl; ./run_realise_stage.sh b 200 4
cat out/mg1/realise_b1.jsonl out/mg1/realise_b2.jsonl > out/b_all.txt; ./run_d.sh 300 6
#    project graph: callers of rebuilt callees get call candidates (callees first)
python -u run_pg.py mg1 pg1 realise_b1.jsonl,realise_b2.jsonl,realise_d1.jsonl,realise_d2.jsonl 300 6 3
# 3. LABEL (rebuilt / can't + one reason)
python report.py
# 4. FRESH CHECKS vs the REAL JS (aimed + literal + mutation + object-field + random, hangs left out) and programs for the printer
rm -rf out/rust; python -u mkcases_mg2.py
# 5. RUST: one crate per library, -D warnings, clippy -D warnings, tests, Rust vs real JS
for l in $(ls out/rust/progs_*.json | sed 's#.*progs_##;s#.json##'); do node ts/rust_check2.ts $l > out/rust/log_$l.txt 2>&1; done
# 6. THE SCORE (hand-found wrongs are in out/hand_wrong.json; hand check inputs: python hand_extra.py NAME...)
python final.py
