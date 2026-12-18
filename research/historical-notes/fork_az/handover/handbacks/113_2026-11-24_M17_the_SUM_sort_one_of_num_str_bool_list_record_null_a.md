time: 2026-11-24T16:14:25.990Z
source: agent-ade6e0ada06312e29.jsonl
(helper output, saved verbatim; not owner text)

# M17: the SUM sort ("one of num|str|bool|list|record|null|absent") + real-shaped data (2026-11-24 night)
(Written by a helper agent; the main session should read model/m17/out/*.jsonl and PASS_LINES.md. All numbers below come from scripts in model/m17/. Single seed, no re-runs.)

## Summary
1. DONE: new SUM sort in the concept language: type-test `typeis:<shape>`, per-shape split `case:<sum>` (each branch gets the value narrowed to its shape), `up:<shape>` (put a value into a sum), `NULLV`, `ABSV`. ANY = the sum of the 8 shapes that do not fail (absent, bool, null, num, str, list<num>, list<str>, rec{a:num,b:str}); real fn/cls/map/set/big shapes are dropped, and so are rows that need them and rows where the real function fails.
2. Two readings of the evaluator (interpreter vs printed JavaScript run in node) agree: 400 programs, 11,496 table cells, 0 disagreements.
3. DONE: real-shaped data engine: 42,000 toy items copy the real train concepts' signature (union share 56.7% vs real 58.3%), statement count and phrasing, and make 52% of programs use typeis/case. Plus 35,924 old toy items re-read in the new vocabulary. 0 evaluator errors.
4. COVERAGE (whole-repo held-out, no-twin, >= 12 rows, 206 concepts): expressible 33 (16.0%) before, 83 (40.3%) after = 2.5x. On all 481: 12.5% -> 62.4%.
5. MAIN TEST (83 whole-repo no-twin concepts, E81 protocol): right on untouched odd rows: M17 23 (27.7%), old toy-only decoder 1 (1.2%), new vocab with toy data only 21 (25.3%).
6. BUT 20 of the 23 are constant-output concepts. The wrong-spec control also gets 21. On the 63 non-constant no-twin concepts: M17 3, old 1, control 1. NOT shown on no-twin.
7. On all 300 whole-repo held-out concepts (twins included): M17 right 117 (39.0%), control 73, toy-data-only 94, old 12 (of the 60 it can express). Non-constant: M17 47 of 226, control 3, toy-data-only 24, old 10. Real-shaped data doubles the non-constant hits here, but most of them have a twin in train.
8. PASS LINES: C1 PASS, C2 PASS, C3 PASS, D1 PASS (23 >= 2x1), D3 PASS (tie, 1 vs 1), D2 FAIL (control 21 > half of 23), D4 FAIL (2 of 5).
9. Honest verdict: the sum sort makes real code expressible (coverage x2.5) and the decoder finds real type-test and identity-on-any concepts. On truly new (no-twin) concepts it is NOT proven better: 3 non-constant hits, control 1.
10. Next: no-twin non-constant is the real target; the missing pieces are lists of any (blocked), records with many fields, and Date/regex ops.

## Tables
Coverage (concepts with >= 12 raw rows; "new" also needs >= 12 rows left after dropping rows outside the sorts):

| set | n | old rule | new rule | x |
|---|---|---|---|---|
| whole-repo held-out, no-twin (FINAL) | 206 | 33 (16.0%) | 83 (40.3%) | 2.5 |
| whole-repo held-out, all | 481 | 60 (12.5%) | 300 (62.4%) | 5.0 |
| by-file held-out, no-twin | 278 | 27 (9.7%) | 111 (39.9%) | 4.1 |
| by-file held-out, all | 974 | 150 (15.4%) | 640 (65.7%) | 4.3 |

Final test, no-twin whole-repo, 83 concepts (63 non-constant output; 38 with a union/any input):

| run | fit | RIGHT (odd rows) | non-const right | union-input non-const right |
|---|---|---|---|---|
| M17 (toy + real-shaped), real spec | 28 | 23 (27.7%) | 3 | 2 |
| M17, wrong-spec control | 25 | 21 (25.3%) | 1 | 1 |
| new vocab, toy data only | 24 | 21 (25.3%) | 1 | 0 |
| new vocab, toy data only, control | 22 | 20 | 0 | 0 |
| OLD toy-only decoder (33 items it can express) | 2 | 1 (1.2% of 83) | 1 | 0 |
| OLD control | 0 | 0 | 0 | 0 |

Secondary (no pass line), all 300 whole-repo held-out concepts (74 constant-output, 228 with union/any input):

| run | right | non-const right (of 226) | union-in non-const right |
|---|---|---|---|
| M17 real spec | 117 (39.0%) | 47 | 38 |
| M17 control | 73 | 3 | 3 |
| new vocab, toy data only | 94 | 24 | 15 |
| OLD toy-only (60 items) | 12 (4.0% of 300) | 10 | 0 |
| OLD control | 1 | 0 | 0 |

Dev check (60 by-file concepts, 3-epoch nets, before the final nets): M17 22 right, toy-data-only 15. Training: 8 epochs, val acc 0.617 (toy-only 0.619; the real-shaped data is harder).

## 3 real examples (all whole-repo held-out)
1. `isCloneable` (one any input, bool out): found `typeis:list(IN0)` = "is it a list". Right on odd rows, control wrong. The old decoder cannot even express this input.
2. `cloneSearchParameters` / `clone` (any in, any out): found `IN0` (identity on the sum sort). Right, control wrong. These have twins in train.
3. `mode` (NO-twin, any in, num out): found `case:U(IN0,N:-1,N:5,N:0.5,N:1,N:-1,N:-1,B0,N:12)`. Right on odd rows but the wrong-spec control is also right: junk that fits a near-constant table, NOT a real solution. Counted as right by the protocol; do not trust it.

## Limits
- No-twin non-constant result is 3/63 with control 1: too few to claim anything. The big wins are constant outputs (control gets them too) and twin concepts.
- "Expressible" is generous: rows outside the sorts (fn/cls/map/set/big values, failing rows) are dropped. Test rows are the same filtered rows for every run, so the comparison is fair, but real functions on those shapes are not covered.
- Still blocked: list of any (703 train concepts), fn-typed inputs, class instances, records with Date/regex-like needs; records are only the 18 record sorts seen >= 5 times in train.
- Toy programs are random programs; statements are templates (type, finite, whole number, len relations...), no real "rejects" statements. The sum-sort sampler often makes odd programs (case with 8 equal branches).
- Many "right" answers on real concepts are near-constant fits (as in E81/E86).
- Single seed, one run per cell; no confidence intervals. Concepts of the same repo are not independent.
- Real-shaped data engine = signature copy + random programs; no real code labels.

## Files (model/m17/)
PASS_LINES.md (written before the final runs), sorts.py (sum sort, value-in-sort test), m17lib.py (vocab/tree grammar/build/spec encoder, copy of m16lib + SUM tokens), vocab17.py, items17.py (real concepts -> items), make_sets.py (test/dev sets + coverage table), data17.py + gen17.py (real-shaped engine), conv_old.py (old toy items in new vocab), train17.py + net.py (copy of m16b net_B training), sampler17.py, eval17.py (E81 protocol), run_final.sh, final_summ.py, summ17.py, crosscheck17.py (two-evaluator check), ts/eval17.ts (evaluator A + printed-JS B), ts/srv17.ts (checker server), out/ (net17.npz = M17, net17_toyonly.npz = ablation, items_*.jsonl, set_*.jsonl, test_*.jsonl results, real_shaped.pkl, old_toy.pkl, logs). Old toy-only baseline = model/innov/dec/e81.py + out/net_final.npz (unchanged).

## Re-run
`cd model/m17; . ./env.sh` (OMP/OPENBLAS/MKL threads = 2). Then `python vocab17.py; python items17.py; python make_sets.py; python gen17.py 0 1 42000 out/real_shaped.pkl 11; python conv_old.py 36000 out/old_toy.pkl; python train17.py 8 out/net17.npz 512 out/old_toy.pkl,out/real_shaped.pkl 8` (toy-only: sources = old_toy.pkl only, out/net17_toyonly.npz), `python crosscheck17.py out/real_shaped.pkl 400`, `sh run_final.sh`, `python final_summ.py test_nt` and `test_all`. Whole thing is about 30 min on 2 threads. Needs NODE_PATH=tsmeasure/tools/node_modules (set in env.sh).
