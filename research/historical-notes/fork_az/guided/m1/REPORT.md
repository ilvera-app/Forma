# M1 REPORT: mathematical encodings of intent and taste (2026-12-07)
Plain words. Pass lines first: PASS_LINES.md (one amendment, written before any model ran). Definitions and proofs: MATH.md. Code: common.py, ma.py, mb.py, mc.py, md.py, md_b.py; outputs ma_out.txt, mc_out.txt, md_out.txt, mdb_out.txt. Exact world = fork_az/work2/bool10.bin (copied, not changed): 331,590 functions, exact min size <= 10.

## Verdict (one line)
The maths is clean and exact (cubes, meet, question-splitting, spectral code all check out with 0 errors), but NOTHING predicts or guides taste better than the simple baselines: size-from-spectrum FAIL, near-twins-are-near FAIL, taste prior in questions FAIL, taste-field descent FAIL (worse than plain size search).

## What was built (3 structures; 5 others only listed in MATH.md)
1. Spectral code SC: sorted |Walsh| per degree level (64 numbers). A class function for renaming + negation (THEOREM 1, proved, also checked 20,000/20,000).
2. Intent cubes: a partial truth table (0/1/*). Refinement = fill rows, composing intents = meet. THEOREM 3: and/or/xor/not on cubes is EXACT (Kleene lift): a spec arithmetic.
3. Taste field: tropical defect D(t) = sum over nodes of (size - exact min size of that node's behaviour), descent over the 44 textbook laws.

## Table (every pass line, no rounding)
| Line | Needed | Got | Result |
|---|---|---|---|
| MA1 SC predicts 9 vs 10, train <= 8 | AUC >= 0.70 | SC boosting 0.508, SC+ANF 0.564, SC kNN 0.464 | FAIL (early kill hit: < 0.60) |
| MA1 orbit-aware group split (held-out SC groups, sizes 3-10) | AUC >= 0.70 | SC 0.646, SC+ANF 0.794 | SC FAIL; SC+ANF passes 0.70 but see MA2 |
| MA2 beat best baseline by 0.03 | | split 1: linear 0.654, J-C 40 features 0.623 beat SC. split 2: J-C 40 features 0.831 beats SC+ANF 0.794 | FAIL |
| MA3 shuffled labels | <= 0.55 | 0.47 / 0.51 | pass |
| MB1 SC equal on orbit mates | 100% | 20,000 / 20,000 | PASS (a theorem) |
| MB2 near-twins (<= 2 rows apart) have near codes | median L1 <= 0.5 x random | 128 vs 160 = 0.80 (shuffled-code control 160) | FAIL |
| MB3 nearest code neighbour has similar size | <= 0.7 x random | 0.555 vs 0.600 = 0.93 (control 0.88) | FAIL |
| MC1 cube algebra exact | 0 errors | 22,964 lift checks + 60,000 meet-law checks, 0 errors | PASS |
| MC2 refinement monotone, N = N0 + N1 | 0 errors | 20,000 steps, 0 errors | PASS |
| MC3 question asker (max info gain) vs random / fixed order | <= 0.8 x best simple | 18.7 questions vs 32.2 (random), 45.3 (fixed) = 0.58 | PASS (but log2 of 331,590 = 18.3, so it is just good 20-questions) |
| MC4 taste prior helps questions | <= 0.9 x uniform gain | 19.20 vs 19.37 = 0.99 (stop at "unique"); 18.96 vs 19.17 = 0.99 (stop at 90% posterior) | FAIL |
| MD1 taste-field best-first reaches exact min size | >= plain size + 5 pts (200 tasks) | taste 66.5%, plain size 93.5%, greedy 64.0%, taste with small memory (sizes <= 6) 61.5% | FAIL (taste is 27 points WORSE) |
| MD2 beats random walk by 20 pts | | 66.5 vs 0.0 | pass, but meaningless next to plain size |
Extra (not a pass line): budgets 20 / 60 / 120 expanded states: plain 82 / 87 / 96, taste 66 / 69 / 70. Plain wins at every budget.

## What the numbers actually say (plain)
- The world is tiny in spectrum: all 331,590 functions fall in only 119 spectrum types (2 to 11,520 functions each). 89 of those 119 types first appear at size 9. So when you train on sizes <= 8 you have seen only ~28 types, and 88% of the 9/10 test functions are in types never seen: the code cannot extrapolate (AUC 0.51). Even a perfect "class mean" using all data only reaches 0.694 (oracle upper bound for any model that sees only SC). So SC alone cannot pass 0.70 here: its limit is under the line. J-C's 0.62-0.65 line stands.
- Near-twins are NOT near in spectrum: flipping 1-2 rows moves the spectrum about as much as a random pair (0.80 of random; the shuffled control is 1.0). Also very few functions have a neighbour 1 row away at all (0 of 200,000 tries; 5,000 pairs needed up to 2 rows).
- A real structural fact (just a fact, not a win): the 64 intent rows are enough: a good asker identifies a function of the world in about 19 questions (information limit 18.3). Random rows need 32, fixed order 45.
- Taste as 2^-size prior does not help ask fewer questions (0.99): the world's mass is mostly at size 10 anyway.
- Taste field: my defect energy uses the exact table as an oracle and STILL loses to "just prefer smaller". Reason I believe (not proved): inner subterms that are already minimal pull the search away from useful expansions; plain size with 44 laws from a 17-node start is nearly solved (93-96%).

## Honest caveats
- SC takes few values, so MB2/MB3 are weak tests of "near code"; they fail as written.
- MA split 1 "drop seen groups" variant would remove nearly all training data; I amended the plan (before running) to use no-drop + a group split.
- MD start programs are random inflations of minimal programs (mean start size 17.3 vs min 7.5); a harder start may change the picture. Not tested.
- MC targets: sizes 8/9/10 only; "unique in world" assumes the target is in the size <= 10 world.
- Nothing here was learned; all structures are fixed formulas.

## 3 best next ideas
1. Use cubes (MATH.md, Theorem 3) as the real intent type in the arena: exact spec arithmetic plus the max-gain asker (19 questions) is a working, proven piece. Test it on the real-pool functions with probe rows instead of 64 rows.
2. Defect energy with a LEARNED m-hat (needs a size predictor that actually works; J-C and MA say none exists yet) so it is not an oracle; or use it only to prune, not to order.
3. Spectrum as a retrieval key for real code (behaviour fingerprints on 450 probes): spectrum types are few and class-level, so try them as a cheap bucket key for the memory/coverage problem, not for taste.

## What would make me drop this line
Taste field loses to plain size at all budgets even with an oracle, and SC cannot exceed 0.694 even with all data: drop "encode taste in spectrum/defect". Keep only the cube algebra (it is exact and useful).
Processes: all mine ended. Disk fine.
