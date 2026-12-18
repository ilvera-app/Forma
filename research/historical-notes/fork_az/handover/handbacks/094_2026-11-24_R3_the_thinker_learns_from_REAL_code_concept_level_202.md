time: 2026-11-24T08:07:57.620Z
source: agent-a2e820b4fc1155920.jsonl
(helper output, saved verbatim; not owner text)

# R3: the thinker learns from REAL code (concept level) (2026-11-24)
(Written by a helper agent. All code and numbers are in model/r3/. Pass lines were written in model/r3/PASS_LINES.md BEFORE the final runs and not changed. Every number below is the mean of 3 seeds, on REAL held-out concepts, split by file.)

## Summary
1. SHARPEN (see 1-2 statements of a real concept, predict the rest): F1 79.8 (1 statement shown) and 78.2 (2 shown). The best frequency baseline gets 63.4 and 55.2. Pass lines S1 and S2: PASS (+16 and +23).
2. BIG CAVEAT on 1: 245 of the 364 real held-out concepts have an exact twin in train (same types, same statements; locales, compat variants). On those F1 is 87.1. On the 90 NEW ones F1 is 61.6 (hard part only, non-trivial statements: 37.7). Real, but weaker than the headline.
3. Graph edges help a little. With edges 79.8, no edges 78.3, random edges 77.7. On the 104 concepts that have a neighbour: 87.8 vs 84.6 (+3.2). S3: PASS as written (it said "concepts that have a neighbour"); over all concepts the gain is only +1.5.
4. USES (which functions of its repo does it call; pool 377 functions on average, 92 true edges from 67 held-out callers): FAIL. The best point has precision and recall both about 27%. Pass line U1 (50% and 50%): FAIL.
5. U2 (recall at precision 50%, at least 10 points above popularity): PASS only on paper: 12.3% vs 0% (popularity never reaches 50% precision). Top-1 call guess is right 28% of the time (popularity 22%).
6. KIND: 96.3% right from types plus table only (majority 59.2%); every kind recall is 85% or more. With statements: 96.1%. K1 PASS, K2 PASS. This is easy because the type shape and the table tags show the kind (union input = "shape", stub = "callback").
7. REJECTS (which input shapes the function accepts): F1 78.4 vs frequency 58.3 (union members hidden from input). K3 PASS. Only 42 held-out concepts.
8. TRANSFER: toy-only reaches 55.2 on real (the real frequency baseline trained on toy is 51.7). Toy knowledge transfers weakly: T3 FAIL.
9. Real+toy 80.2 vs real-only 79.8: toy adds nothing to real (T2 FAIL). Real data does not help toy either (88.3 vs 88.4, T4 FAIL). T1 (real+toy beats toy-only on real by 5) PASS (+25), but this only says "real data is what counts".
10. Pass lines: S1 S2 S3 U2 K1 K2 K3 T1 PASS. U1 T2 T3 T4 FAIL.

## Tables
Pass lines (from PASS_LINES.md), result:

| line | need | got | result |
|---|---|---|---|
| S1 sharpen k=1 | best freq + 10 | 79.8 vs 63.4 (+16.4) | PASS |
| S2 sharpen k=2 | best freq + 10 | 78.2 vs 55.2 (+23.0) | PASS |
| S3 edges vs none (concepts with a neighbour) | +2 | 87.8 vs 84.6 (+3.2); all concepts +1.5 | PASS as written |
| U1 recall and precision both 50% | 50/50 | best: both about 27% | FAIL |
| U2 recall at P50 vs popularity | +10 | 12.3 vs 0.0 | PASS (tiny) |
| K1 kind, blurry | maj+15, all recall 50 | 96.3 vs 59.2; min recall 85.1 | PASS |
| K2 kind with statements | 90 | 96.1 | PASS |
| K3 rejects F1 | freq + 10 | 78.4 vs 58.3 | PASS |
| T1 real+toy vs toy-only (real test) | +5 | 80.2 vs 55.2 | PASS |
| T2 real+toy vs real-only (real test) | +2 | 80.2 vs 79.8 (+0.4) | FAIL |
| T3 toy-only vs freq baseline (real test) | +5 | 55.2 vs 51.7 (+3.5) | FAIL |
| T4 real+toy vs toy-only (toy test) | +2 | 88.3 vs 88.4 | FAIL |

SHARPEN, F1 (per-concept set F1, truth counts all hidden statements; "non-trivial" = without "never fails" / "result is a type"):

| train on | test | model k=1 | cond. freq | freq | model k=2 | cond. freq k=2 | model k=1 non-trivial | cond. freq non-trivial |
|---|---|---|---|---|---|---|---|---|
| real | real (n=300) | 79.8 | 63.4 | 31.3 | 78.2 | 55.2 | 64.2 | 28.0 |
| toy | real | 55.2 | 51.7 | 29.1 | 39.1 | 34.1 | 11.1 | 3.8 |
| real+toy | real | 80.2 | 60.0 | 31.0 | 79.9 | 48.1 | 61.5 | 14.5 |
| toy | toy (n=2103) | 88.4 | 80.4 | 48.0 | 84.6 | 71.3 | 68.1 | 40.4 |
| real | toy | 69.7 | 71.2 | 44.6 | 60.3 | 55.1 | 21.0 | 5.2 |
| real+toy | toy | 88.3 | 80.8 | 44.4 | 84.8 | 70.8 | 67.0 | 37.7 |

("cond. freq" = most frequent statements given output type and arity. Real-only on toy is below that baseline: real knowledge does not carry over to toy.)

Graph context ablation (train real, test real, k=1, F1; per-seed values edges 79.1/80.2/80.2, none 77.9/78.6/78.4):

| context | all (n=300) | with neighbour (n=104) | non-trivial |
|---|---|---|---|
| real edges (callees, callers, class-methods) | 79.8 | 87.8 | 64.2 |
| no edges | 78.3 | 84.6 | 60.9 |
| random edges (control) | 77.7 | 82.6 | 59.1 |

SHARPEN by kind (k=1, F1): pure 85.3, shape 75.2, state 100 (n=6), method 84.6, callback 60.1, closure 71.3. Callbacks are the hardest (long lists of callback statements).

USES (67 held-out callers, 92 edges; pool = all functions of the repo; thresholds swept on test = best case; one val-chosen threshold gives P 32% / R 22%):

| score | recall at P>=50% | recall at P>=30% | best F1 | top-1 (P / R) | top-5 (P / R) |
|---|---|---|---|---|---|
| random | 0 | 0 | 0.008 | 1.5 / 1.1 | 0.3 / 1.1 |
| popularity (train in-degree) | 0 | 0 | 0.196 | 22.4 / 16.3 | 8.7 / 31.5 |
| type match + popularity | 0 | 17.4 | 0.221 | 22.4 / 16.3 | 9.3 / 33.7 |
| model, hand features only | 0 | 18.5 | 0.271 | 27.4 / 19.9 | 10.6 / 38.8 |
| model, hand features + token bags | 12.3 | 25.4 | 0.292 | 28.4 / 20.7 | 11.7 / 42.8 |

KIND (held-out: pure 196, shape 43, callback 43, closure 29, state 20; method concepts left out): accuracy 96.3% blurry. Recall: pure 100, shape 86, closure 85, callback 95, state 100. Main mistakes: shape vs closure (both ways). With statements: 96.1% (closure recall drops to 78).

REJECTS: 42 held-out concepts. F1 78.4 vs 58.3 (frequency); exact right set 55.6% vs 38.1%.

## 3 examples (held-out, from out/sharpen_examples.json; shown = the blurry view, constants are not predicted, only the shape of the statement)
1. date-fns isSameDay (pure). Shown: "input0 <= -2203891200000 => result false". Predicted: result is a bool; input0 >= (const) => false; input1 >= (const) => NaN; input1 <= (const) => NaN; never fails. Truth: never fails; result is a bool; input0 >= 1735603200000 => false; input1 >= 1735603200000 => false. F1 88.9 (one wrong guess: "input1 => NaN" instead of "=> false"; "input1 <= ..." was not in truth).
2. trpc pipeReducer (callback). Shown: "when the callback is not set to throw, the result is the first answer of the callback". Predicted 4 statements; only 1 right (the "calls the callback at least once if argument 0 is not empty" one). Truth has 10 (calls exactly once / at most once / at least once / last answer ..., for 2 callback policies). F1 57.1. Typical for callbacks: the model gets the family of statements, not every variant.
3. date-fns/DayParser class, method concept (state). Shown: "calling parse twice with the same arguments = calling it once". Predicted: after parse(..), parse on the same key returns what parse returned; never fails; does not change the observers; same answer again. Truth: exactly these 4. F1 100.

## Limits (plain)
- Twins: 245 of 364 held-out concepts have an exact twin in train. The 79.8 is mostly "recognise the family". On the 90 new concepts it is 61.6 (I did not compute a baseline on just that subset).
- Statements are compared by signature: constants are left out ("input0 >= L"). The model is not tested on predicting the right constant.
- Statements are TESTED statements from R1/R2, not proven; truth = what the reader found, not all that is true.
- USES test is small (67 callers, 92 edges, mostly date-fns, es-toolkit, trpc). Results are noisy. Pool = functions that were kept as readable, not all functions. Popularity uses train in-degree only. Spec text of the callee is visible, names/paths/code never used.
- U2 passes by the letter on a recall of 12.3% from very few predictions; it is not a useful reuse tool.
- KIND is easy because types (union marker, curried scope) and table tags (stub, map) already show the kind. Not a deep result. Method concepts are not in the KIND test.
- REJECTS: 42 held-out items; the input type has its union members hidden; the table helps.
- Toy test (2103 concepts) is made of sub-concepts of the same 6-40 node programs: easy, many repeating shapes.
- Models are small (2 layer MLP on hashed tokens, numpy, not a graph transformer). The context ablation uses one round of neighbour averaging only. No hyperparameter search beyond a quick look; threshold and epoch chosen on a train validation part.
- No toy to USES transfer, no real to toy-cut (CUT) test: concepts have no cuts yet.
- Held-out and test sets are the R2 split (by file); same repos in train and held-out (not a new repo test).

## Files (C:\Users\ilver\Desktop\AI\model\r3\)
PASS_LINES.md, r3lib.py (data, tokens, MLP), sharpen.py, run_sharpen_all.py, uses.py, kind.py, quick1.py (smoke test), thinker2_copy/ (copy of thinker2 code, unchanged, only for reference; not used by the new code), out/: sharpen_ctx.json, sharpen_all.json, sharpen_examples.json (3 examples + twin/novel numbers), sharpen_log.txt, uses.json (with example callers), uses_log.txt, kind_blurry.json, kind_stm.json, kind_log.txt, rejects.json, cache_real.pkl, cache_toy.pkl.

## Re-run
cd model/r3; PY="$LOCALAPPDATA/Programs/Python/Python312/python.exe"
- `$PY run_sharpen_all.py` (about 22 min with 3 seeds: ctx ablation + transfer; env EP=25 SEEDS=3)
- `$PY uses.py` (about 12 min; env SEEDS=3 EP=14)
- `$PY kind.py` (about 4 min; KIND + REJECTS)
Caches are made on first run (delete out/cache_*.pkl to rebuild). No Node needed (reads the existing graph JSON). Nothing outside model/r3 was changed; no processes left running.
