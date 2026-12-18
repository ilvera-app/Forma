# R3 PASS LINES (written 2026-11-24 BEFORE any model run; never changed)
Data: model/real2/out/merged_train.json (train), merged_heldout.json (held-out, split by file). Toy = model/spec/out toy+eff+long30+long100 (train for training, heldout for toy test).
Held-out concept = a function/state/etc concept whose identity (repo+file+name) is in no train graph. No names, paths or code are ever features.
Numbers are means over 3 seeds; F1 = per-concept set F1 of statement signatures (name-free), the truth counts ALL hidden signatures, also those outside the model's vocabulary.

SHARPEN (concept shown with its types + k statements, no table; predict the other statements)
- S1: k=1: model F1 >= best frequency baseline F1 + 10 points (real held-out).
- S2: k=2: model F1 >= best frequency baseline F1 + 10 points.
- S3: graph context: edges (callees, callers, methods) beat no edges by >= 2 F1 points (on concepts that have a neighbour).
USES (given a function, which functions of its repo does it call; pool = all functions of the repo; held-out callers with >= 1 callee)
- U1: some threshold gives recall >= 50% AND precision >= 50%.
- U2: at precision 50% (or the best the model reaches), recall at least 10 points above the popularity baseline.
KIND (pure / state / callback / closure / shape; method concepts left out)
- K1: blurry input (types + table, no statements): accuracy >= majority + 15 points AND every kind recall >= 50%.
- K2: input with statements: accuracy >= 90% (statements can leak the kind; reported as such).
- K3 REJECTS: for any/union inputs, predict the accepted sorts: F1 >= frequency baseline + 10 points (union members hidden from the input).
TRANSFER (SHARPEN, k=1, F1 on the REAL held-out)
- T1: real+toy >= toy-only + 5.
- T2: real+toy >= real-only + 2 (does toy help real?).
- T3: toy-only >= frequency baseline of real + 5 (does toy knowledge transfer at all?).
- T4: on the TOY held-out: real+toy >= toy-only + 2 (does real help toy?).
A line is PASS only if met exactly. A miss is FAIL, reported as FAIL.
