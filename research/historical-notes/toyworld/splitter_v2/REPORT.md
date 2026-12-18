# Learned splitter v2: deep trees, no hand features, taste (toy world, 2026-11-22)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. Wrong programs: 0 of 22,069 (both core.ts evaluators).
2. A. DEPTH: library = only the 6 one-part pieces (x, y, 0..3). Test wishes need 2-7 levels (579 need 4, 254 need 5, 129 need 6).
3. A. 1 proposal per wish, no going back: hand-feature model 1200/1200 (10-15 parts), 100% at every depth: flat.
4. A. 0 fatal wrong picks at every level (8,886 picks). Median 21 checks at 15 parts; search engine 6,273.
5. B. NO HAND FEATURES: a small conv net seeing only raw child wishes (16x16: cared yes/no, value) solved 1198/1200 with 1 proposal (99.6-100% at every depth).
6. B. Fatal wrong picks 2 of 8,381; within half a point of the hand model on every size.
7. C. TASTE ("shallowest AND fewest parts"): programs 1.04x the best size instead of 1.25x.
8. C. But 1-proposal solve rate drops: 77.5% (hand), 91.2% (raw) instead of 100%. FAIL of the "no loss" line.
9. C. With 2 proposals: 98.3% (hand), 99.9% (raw), still small (1.04x / 1.06x), 4-6x more checks, still about 50x fewer than search.
10. Pass lines: A 5/5 PASS, B 3/3 PASS, C: C1 FAIL both, C2 PASS hand / FAIL raw, C3 PASS both.

## What was built (toyworld/splitter_v2/)
- world.ts: same language/engine as engine.ts; library size a setting; exact oracle (measuring only) for shallowest depth d* and fewest parts. Oracle d* = engine depth on all 1,443 test wishes; its can't-build count = generator's "can't" in every run.
- dump.ts: library = only the 6 leaves (pieces up to 3 parts still gave only 1-3 levels). Training = all wishes of programs up to 8 parts + loose versions + child wishes: 30,927 (d* 1-3 only). val8 = 243 held back. Test = 200 random wishes each of 10..15 parts. Labels: A = splits keeping the shallowest depth; C = A splits that also give fewest parts.
- splitter2.py: same generator as v1. Models: "hand" (v1 features, 8,077 numbers); "raw" 3-layer conv net (6,185 numbers, input only the 256 cells per child: cared 0/1, value/64); "rawmlp" (78,269). Conv chosen as THE raw model on val8, before the test.
- verify.ts (both evaluators), analyze.ts (per-level wrong picks via oracle), examples2.py, trace.py, probe.ts.

## Results [TESTED], 1200 test wishes 10-15 parts, k=1
| model | solved | d*=2/3/4/5/6 | size vs best | depth over d* |
|---|---|---|---|---|
| hand-A | 1200/1200 | 100/100/100/100/100% | 1.25x | 0.01 |
| raw-A (no hand features) | 1198/1200 | 100/100/99.8/99.6/100% | 1.20x | 0.09 |
| rawmlp-A (extra) | 1114/1200 | 100/97.3/92.9/90.9/90.7% | 1.12x | 0.11 |
| hand-C (taste) | 930/1200 | 87/85/77/81/86% | 1.04x | 0.21 |
| raw-C (taste) | 1094/1200 | 100/97.5/90.3/87.0/93.0% | 1.07x | 0.15 |
| hand-C k=2 | 1179/1200 | | 1.04x | 0.20 |
| raw-C k=2 | 1199/1200 | | 1.06x | 0.12 |
| rule (not learned) | 0/1200 | | | |
- Checks (median): hand-A 12 at 10 parts, 21 at 15; engine 1,288 and 6,273; k=2 57-128.
- Without taste, size grows with depth: hand-A 1.13x (d*=3), 1.24x (4), 1.34x (5), 1.39x (6).
- Per level (picks/wrong/fatal): hand-A 0 fatal everywhere (7 non-fatal, all at root). raw-A root 1443/64/1, L1 2286/46/1, L2 2368/17/0, L3 1500/4/0, L4 590/1/0. hand-C root 1443/258/113, L1 1662/174/102, L2 1771/68/44: taste errors mostly in the top 3 levels.
- Why taste fails (trace, hand-C, 14 parts): a part was "y-1" (0..14); model picked "add 3" (cheapest-looking), values wrapped to 253..255, nothing could build them -> visible "can't" (not wrong). Taste labels favour big pieces; an overshooting big piece is fatal.
- Extra after pass lines: both labels in one loss (AC) did not help (hand-AC 79%, rawmlp-AC 92%); 0 wrong of 5,350.

## Real examples
1. hand-A, 15 parts, d*=6, 18 checks (engine 8,489): `if x then (x + (if y then (y + (y + (y + 1))) else 2)) else (if y then 1 else 2)`. Hand check x=2,y=3: 12 = wish.
2. raw-A, same wish, 6 levels: `x + (if x then (y + (y + (y + (if y then 1 else 2)))) else (if y then 1 else 2))` (different, correct, raw cells only).
3. raw-A "can't" (1 of 2), 10 parts: row x=0 is y, other rows 11; wrong first pick; visible "can't" after 38 checks.
4. hand-C, 14 parts = best: `if x then (if y then 3 else y) else (y + (2 + (if y then y else 3)))` (hand-A often 18 parts for similar wishes).

## Pass lines (written before the test run)
0 wrong PASS. A1 deep enough PASS. A2 flat with depth PASS. A3 fatal <= 2% per level PASS (0%). A4 checks <= 1/5 engine PASS. A5 median depth over d* <= 1 PASS.
B1 raw >= 95% every depth PASS (lowest 99.6%). B2 raw within 5 points of hand PASS. B3 raw fatal <= 2% per level PASS (0.07%).
C1 taste loses <= 2 points FAIL (hand-C 61.5% at 14 parts; raw-C 84.0% at 15). C2 size <= 1.05x and below A: hand PASS (1.039), raw FAIL (1.072). C3 depth over d* <= 0.25 PASS both.

## TESTED vs PROPOSAL
- TESTED: everything above (leaves-only library, 10-15 parts, d* 2-7).
- PROPOSAL: taste needs a safety signal ("can this child still be built?") next to "how small"; or k=2 only where unsure; more data/epochs for raw.

## Honest limits
- Few choices: 7 possible splits per wish (v1 had 132). Hand model 100% on held training wishes after 1 epoch.
- Simple world: at these sizes every wish is 4 zones (x=0 or not, y=0 or not), each a sum of x, y, constants.
- Raw model still gets help: split rules compute child wishes; value/64 scaling and padding given; it sees only children, not the parent.
- Conv vs MLP chosen by the helper on val8 before the test; MLP alone would have FAILED B1 (90.7% at d*=6).
- Depth 7 barely tested (1 wish). Child wishes can equal training wishes. Non-learned rule is a weak baseline (loops, 0%).
- Library up to 3 parts not tested deeply. CPU about 40 minutes.

## Files and re-run (toyworld/splitter_v2/)
world.ts, dump.ts, splitter2.py, verify.ts, analyze.ts, examples2.py, trace.py, probe.ts, PASS_LINES.md, logs, data_k2/ (lib/train/tests json, model_*.npz, results_*.json, nodes_*.json).
1. `node --max-old-space-size=12000 dump.ts 2 k2` 2. `python splitter2.py train data_k2 hand A` (and raw A, rawmlp A, hand C, raw C, rawmlp C) 3. `python splitter2.py run data_k2 val` 4. `python splitter2.py run data_k2 test` 5. `node verify.ts data_k2 test` 6. `node --max-old-space-size=12000 analyze.ts data_k2 2 test`.
