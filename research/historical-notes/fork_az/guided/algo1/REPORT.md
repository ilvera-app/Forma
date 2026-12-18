# ALGO1 REPORT: algorithm landscape (2026-12-08). Plain words. Pass lines are in PASS_LINES.md (written first).
Code: w/ (bw.py, methods.py, run_a.py, run_a2.py, round_a.py, tight_a.py, wb*.py, run_b.py, real_pool.py, audit.py). Dataset for LEARN1: export/ (README.md explains every file). Round notes: progress.md. Raw numbers: round1_results.json, round2_results.json, round3_B_results.json, round3_B_strict.json, tight_results.json, pareto_r1_r2.json, ablation_laws.json, real_pool_results.json, audit_final.json.

## Short answer
- The loop works. Behaviour in, many different programs with exactly the same output out, all checked. World A (boolean, 6 vars): 1,970 behaviours, mean 451 distinct normal-form programs each found (export keeps 100 each). World B (8 bit integer functions): 900 behaviours, mean 25 variants each in 5 classes (straight-line, loop, recursion, split tables, full table).
- Correctness: 265,727 exported variants re-read from disk and re-checked with a different evaluator on the COMPLETE domain: 0 wrong. (95% upper bound on the error rate about 1.1e-5, rule of three.) These checks are proofs for each variant (domain is complete), so the remaining risk is a bug in ids or tables, not luck.
- NOT achieved: the diversity-vs-control line L3 (see below). NO cheaper algorithm was found (0). MAP-Elites novelty search did NOT beat plain random parent choice. Method 3 on real code is only started (counting), not done.

## Pass lines and results
| Line | Needed | Got | Result |
|---|---|---|---|
| L1 coverage | >= 500 behaviours with >= 20 distinct verified | 1,970 of 1,970 (export cap 100; raw mean 451). Strict reading, exact and complete, programs <= 8 nodes only: 614 behaviours have >= 20 (259 within min size + 2) | PASS |
| L2 shapes | >= 300 behaviours with >= 10 distinct D3 shapes | 1,970 of 1,970 (mean 94 shapes among exported) | PASS |
| L3 diversity vs shallow control | new mean distance >= control + 0.15 AND new > control in >= 90% | 0.954 vs 0.916 (+0.038), 79.7% of 542 behaviours. After the fact: shape-erased 0.897 vs 0.822 (+0.075, 80.8%); size matched same. | FAIL |
| L4 correctness | 0 wrong, plus second evaluator on 20k | 0 wrong of 197,000 (run) , 0 of 20,000 (numpy), 0 of 265,727 (final audit of files) | PASS |
| L5 a method beats plain enumeration | decomp / laws / mutation > enum in D3 per behaviour | enum 9.6, lawsat 186, decomp 160, mutation (MAP-Elites) 37, construct 4.5. | PASS |
| L6 cheaper forms | report count, hand check | 0 cheaper (unique operator nodes below the exact minimum). 63 behaviours have a form with 1 less depth for 1 more node (known balancing). Round 1 showed 42 "wins", all leaf-sharing artefacts: retracted. | none found |
| L7 export | stable, documented, updated each round | export/ + README.md, written in rounds 1, 2, 3 | PASS |
| L8 world B | >= 100 behaviours with >= 5 algorithms in >= 3 classes | 891 of 900 (157 have all three real algorithm classes: straight-line, loop, recursion) | PASS |

## Why L3 failed (checked, not guessed)
The shallow control is NOT shallow in this metric. Its distance is 0.92 already, because two different programs over 6 variables share few sub-terms. What the control cannot do is make many variants: 3.65 normal-form distinct programs per behaviour (only 27.5% of behaviours give 5 or more) against 451 for the new methods (decomp 216, lawsat 211). The difference is in COUNT and in reaching other shapes (D3 shapes 3.4 vs 94), not in pair distance. My pass line was badly chosen; I do not turn it into a pass.
Also: the new variants are often large and look random (hand look at 21 variants of 3 behaviours: all equal, many are 2 to 3 times the minimal size and look like obfuscations). Export has `size` and costs so LEARN1 can filter. The compact, near-optimal landscape is the exact table: for size-6 behaviours mean 19 distinct programs with <= 8 nodes, for size-7 and 8 only 1.9 and 1.6.

## What was built (short)
World A: exact engine from fork_az/work (all 4.95M trees <= 8 nodes, 27,234 behaviours), kept ALL trees by behaviour instead of dropping them. Methods: enum; decomp = "extensional e-graph": T = A op B for any pair of behaviours A, B of min size <= 8 (C scan 27k x 27k x 3 ops, 5 s), with children taken from the stored trees, so programs reach 17+ nodes; lawsat = apply 189 directed laws (textbook + t4 from-scratch basis + 6 mined families) to a fixpoint-ish closure (size cap min+8, only irredundant states); mutation = replace a subterm by any equal-behaviour pool tree, with MAP-Elites (cell = size/3, depth, op set, shares) or random parent; construct = Shannon (random var order), ANF, DNF, CNF (QM prime implicants), left/balanced/random association; control = minimal program + 1 to 3 shallow rewrites. Filter "irredundant" (no node equals a child, no constants) removes padding like (or x x). D1/D2/D3 as in PASS_LINES.
World B: loop bodies up to 3 ops (22,898) run as LSB fold, MSB fold, recursion on x>>1, with 13 output maps and 3 start values, dedupe by whole state trace; straight-line search up to 3 ops against the loop behaviours; nibble divide-and-conquer and two-table forms found by exact test; full table always. V1 = a separate scalar interpreter for every text.
Real pool: g2 units grouped by identical 1863-probe row (read only).
Store: both worlds ingested into store1 (A 236,527 units in 19 MB, B 29,285 units in 2.9 MB); verify_full clean; units = variants, classes = behaviours.

## Per-method yield (world A, per behaviour, each method alone; candidates are checked)
enum 14.5 normal-form / 9.6 shapes; decomp 216 / 160; lawsat 211 / 186; mutation (round 2) 38.6 / 37.2; construct 5.4 / 4.5; control 3.65 / 3.4. Variants found by one method only: decomp 401,710; lawsat 382,863; mutation 32,648; enum 9,762; construct 7,425. Wrong candidates in 2.3M: 0. Many decomp and enum candidates are redundant (49% and 66% rejected by the irredundant filter); lawsat and construct keep ~all.
MAP-Elites vs random parent (150 behaviours, 300 steps, same start): D3 19.9 vs 20.0; MAP-Elites better in 43%, worse in 45%. No gain from novelty search here.

## AID index (honest proxy; no training happened in this helper)
Everything is generated by the engine and verified, except: the law files (44 human textbook rules, 94 self-found by t4, 6 mined) and the textbook construction schemes (Shannon, ANF, DNF, CNF, loops as templates in world B). Ablation (120 behaviours, same budget): textbook-only rules 194 normal-form variants, self-found-only rules 34, no rules 1. Variants from lawsat are 43% of the union (unique to lawsat); about 80% of their yield needs the human rules. So roughly one third of the new variants depend on human knowledge (proxy), the rest on exact search alone. The loop grammar of world B is human-chosen.

## World B notes
- 900 targets (a random 900 of 2,486 behaviours that have both a loop and a straight-line program). Strict view (drop programs with constant-only sub-expressions): 22,506 variants, 25 per behaviour, 891 behaviours with >= 5 and 492 with >= 20.
- Wide judge (16 / 32 bit, constants taken literally): only 46% of variants agree with the most common wide behaviour. By class at 16 bit: LSB loops 33%, MSB loops 51%, straight-line 58%, recursion 77%. So "same at 8 bit" is far from "same algorithm". Variants are labelled plurality / minority in tiers.
- The shift rule check (saturating vs masked) is empty in world B (only constant shifts below width).
- No hand check of world B loop variants was done (only the interpreter check). Many loops are probably small reformulations of one idea; the trace-dedupe only removes identical state traces.

## Real pool (read only)
342 behaviour classes (equal rows on 1863 probes, >= 8 distinct values, units structurally different by 3-gram token distance >= 0.5) have >= 2 implementations; 322 across >= 2 packages; 106 have >= 3. Weak tier R0: equal on probes is not proof. Hand look at 6 pairs: colorette vs nanocolors bold/red (same idea, different code, plausible equal), lodash upperFirst vs underscore.string capitalize (differ on non-ASCII and the second argument: NOT equal in general). So treat R0 as candidates only. Decomposition (K2/ARENA2 style) and mutation+verify on real code were NOT done tonight.

## Curve and rounds
Round 1: 1,970 behaviours, raw union mean 434. Round 2: 451 (+17, mutation arm). Round 3: world B 900 behaviours, real pool 342 classes. No learning loop, so no exponential curve to show; the only growth measure is behaviours x variants covered per round. Time per round: 15 to 40 min wall (round 1 was 20 min of search plus 10 min of checks; round 3 about 35 min).

## 3 next ideas
1. Make the dataset smaller and meaningful: keep only variants within +4 nodes of the exact minimum (and a cost-aware Pareto set), and give LEARN1 pairs (A, B, "how they differ"). The 100-per-behaviour export is mostly large obfuscations.
2. Real DAG search (shared sub-results) for cost wins: today 0 cheaper forms because variants are built as trees. Run the engine on DAGs with behaviour dedupe at 8 to 10 unique nodes.
3. Real code: for the 342 R0 classes, test equality with more probes (fuzz) to get tier R1, then use K2 decomposition to build alternatives with proof by execution.

## What would make me drop this line
If LEARN1 trained on this export is not better than trained on the shallow control with the same number of programs, then count of variants is not the useful part and only the exact near-minimal landscape matters.
