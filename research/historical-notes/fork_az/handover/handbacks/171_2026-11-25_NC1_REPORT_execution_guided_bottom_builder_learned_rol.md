time: 2026-11-25T18:11:36.161Z
source: agent-ae95df63c0d2a19b4.jsonl
(helper output, saved verbatim; not owner text)

## NC1 REPORT (execution-guided bottom builder + learned role policy)

## Summary
1. Built nc1/eng.ts. It is a bottom-up engine with value pools, value-equal merging, map/filter/fold, an exact checker, and a decision-list "unify" step. A learned policy (role heads) picks which pieces to combine.
2. The policy sees each piece's values on the rows next to the target, and scores the piece for every (op, argument slot). Only the top-M pieces per role are combined, and M widens until time runs out.
3. NC1 uses the old language (num/str/bool/list/rec, map/filter/fold). It has NO MG2 loops, Map/Set, recursion, or callee calls.
4. Proxy 1000 items at 2 s CPU: NC1 0.594, unguided enumerator 0.552, f1 net 0.512 (main's recount). The net was not rerun by me. "Over" answers are 2.2%, above the 1.0% line, so A1 FAILS.
5. The learned part adds almost nothing on top of unify. PROXY400: unguided 0.570, unify only 0.610, unify + heuristic score 0.6025, unify + learned 0.6175. The gain from unify is real. The gain from learning is under 1 SE.
6. LEARNING CURVE is flat: 10% 0.580, 30% 0.615, 100% 0.6175. Round 2 (own traces) 0.625. A2 and A3 FAIL: it does not "keep getting better with more data".
7. Loop, layer subset (12 of 15 planned projects, 220 roots): NC1 right 212, WRONG 0. The same projects in lay_base give 207, and in lay_rest 211. Noise is 4, so B1 FAILS (+5 only, needs at least +8).
8. Complementarity (PROXY400): the sketch-and-fill hybrid solves 309. NC1 adds only 9 more (318 together). The net and NC1 together solve 291, against 247 for the net alone. The sketch hybrid is the stronger core. NC1 is a small add-on at best.
9. Not run: long30, long100, never-solved concepts, and the migration libraries (the engine has no MG2 vocabulary). They count as FAIL.
10. Verdict: NO-GO for "the learned policy makes the bottom builder keep gaining". Unify (execution-guided decision lists) is a small real gain, and WRONG stayed 0 in the loop.

## PASS_LINES result (nc1/PASS_LINES.md, written before the final runs, not changed)
| Line | Result | Verdict |
|---|---|---|
| A1 proxy 1000, 2 s, at least max(net, unguided)+3 pts, over <=1% | 0.594 vs unguided 0.552 and net 0.512 (+4.2 pts); over 22/1000 = 2.2% | FAIL (over rate) |
| A2 learning curve rises >1 SE each step | 0.580 -> 0.615 -> 0.6175; validation AUC 0.977 at 10%, other values in the policy json files | FAIL (second step +0.25 pts) |
| A3 round 2 at least +2.4 pts over round 1 | 0.625 vs 0.6175 (+0.75) | FAIL |
| B1 loop layer: right >= base + 2 x noise and >= +5 | +5 vs lay_base, +1 vs lay_rest, noise 4 | FAIL |
| B2 long30 / long100 / never-solved | not run | FAIL (not run) |
| B3 migration > 6 of 35 | not run | FAIL (not run) |
| C wall <= baseline + 10% | 1727 s vs 1840 s (lay_base) and 2648 s (lay_rest), on NC1's 12 projects | ok, not a pass line by itself |

## Tables
PROXY400, 2 s CPU per item. SE is about 2.4 pts.
| Arm | correct | over | b0 | b1 | b2 | b3 |
|---|---|---|---|---|---|---|
| unguided (my code) | 0.570 | 3 | 0.96 | 0.67 | 0.38 | 0.27 |
| unify only | 0.610 | 9 | 0.96 | 0.66 | 0.47 | 0.35 |
| unify + heuristic score | 0.6025 | 6 | 0.94 | 0.68 | 0.42 | 0.37 |
| unify + learned, 10% data | 0.580 | 7 | 0.91 | 0.64 | 0.40 | 0.37 |
| unify + learned, 30% data | 0.615 | 7 | 0.95 | 0.64 | 0.47 | 0.40 |
| unify + learned, 100% data (round 1) | 0.6175 | 7 | 0.96 | 0.66 | 0.46 | 0.39 |
| round 2 (+ own traces) | 0.625 | 8 | 0.96 | 0.68 | 0.48 | 0.38 |
| dx1 enumerator, 2 s wall | 0.6075 | | | | | |
| f1 net | 0.6175 | | | | | |

My 2 s is CPU time. dx1's 2 s is wall time, so the runs are not exactly the same clock.

PROXY 1000, 2 s CPU:
| Arm | correct | over | b0 | b1 | b2 | b3 |
|---|---|---|---|---|---|---|
| NC1 (round 2) | 0.594 (SE 0.016) | 22 | 0.96 | 0.60 | 0.46 | 0.36 |
| unguided | 0.552 | 13 | 0.96 | 0.64 | 0.36 | 0.24 |

Unify solved 66 of the 1000 items. Main's counts: net 51.2%, sketch-and-fill 76.6%.

Round 2 is confounded. It has about 70% more items than round 1 and its data comes from the policy's own search. I ran no control with the same extra items from unguided enumeration.

Loop, layer, first 12 of 15 planned projects (every 4th project), 220 roots:
| Run | right | WRONG | wall |
|---|---|---|---|
| NC1 | 212 | 0 | 1727 s |
| lay_base | 207 | 0 | 1840 s |
| lay_rest | 211 | 0 | 2648 s |

NC1 was tried first on each concept (1 s, hard 6 s), then the net as fallback. It solved 1383 of 1962 engine calls inside the loop (all 15 projects in the log). The run was cut by me after project 12; projects 13-15 were not finished.

## 3 real examples (from out/ files)
- Unify: size-17 true program `if(lt(3, slen(f15_0)), 5, 4)` found at size 7 in 39 ms. A size-12 item `if(lt(get(r,"x"),1), rec(1,"-"), rec(3,"-"))` was found in 96 ms by joining two pieces with a condition.
- Loop: concept `lcat(ar411, list(er410))` solved by the engine in 69 ms. Layer project 95/1 was rebuilt 12 of 12 with the engine first, in 13 s against 27 s for a similar baseline project. This is one small project.
- Failure: the true program `add(sub(neg(lget(f16_0, 2, 0.5)), 1), f16_1)` (size 9, with a literal 0.5) is not found in 1-2 s. Many failures in buckets b2 and b3 are like this. Also, the first 60-item test hit all four unify successes only on items that would have been found anyway.

## Limits
- Lambda bodies (map/filter/fold) are searched unguided, because the body targets are unknown.
- The policy is per-piece (role heads). It has no pair scoring and no ExeDec-style subgoal net.
- rf1 checked facts and callee/library moves were not used. Items from the f2 training pool were filtered to the engine's ops; 'call' items were dropped.
- Training data is about 3,870 items (only the policy's first 10%/30%/100% of that), in the small-data regime. The curve may still rise with 10x more, but I did not show it.
- Only 12 of the planned 15 layer projects ran, in one run per arm. WRONG 0 is for the loop only. The proxy shows "over" answers of about 2%.
- CPU-time budgets are used for fairness under load. Wall clock in the loop was uncontrolled, as the machine was shared.
- Migration, long30/long100 and never-solved sets were not run. SF1's numbers were not available (no sf1 folder in sight).
- The 40-60 item smoke tests used wall time. Do not compare those with the tables above.

## Files
- C:\Users\ilver\Desktop\AI\nc1\eng.ts (engine, policy, unify, serve mode)
- C:\Users\ilver\Desktop\AI\nc1\train_policy.py
- C:\Users\ilver\Desktop\AI\nc1\PASS_LINES.md
- C:\Users\ilver\Desktop\AI\nc1\summ2.py, cmp_loop.py, chain.sh, bg.sh
- C:\Users\ilver\Desktop\AI\nc1\runs\pol_r1_0.1.json, pol_r1_0.3.json, pol_r1_1.0.json, pol_r2.json
- C:\Users\ilver\Desktop\AI\nc1\out\a_*.jsonl (PROXY400 arms), b_*.jsonl (PROXY1000), gen_*.jsonl, tr_*.jsonl
- C:\Users\ilver\Desktop\AI\nc1\loopc\ (copy of r10/loopc with NC1Realiser in dec.py)
- C:\Users\ilver\Desktop\AI\nc1\loopc\out\lay_nc1_r1.jsonl

## Re-run
- Data: `bash nc1/bg.sh NAME data/train_items.jsonl gen 400 0 4000`
- Train: `python train_policy.py runs/pol.json out/gen_a.jsonl,out/gen_b.jsonl FRAC 20 192`
- Eval: `NC_GUIDE=1 NC_UNIF=1 NC_CPU=1 bash nc1/bg.sh NAME data/items400.jsonl guided 2000 0 400 runs/pol_r2.json`
- Loop: `cd nc1/loopc; NC1=1 NC1_POL=<abs pol.json> NC_UNIF=1 NC_CPU=1 NC_GUIDE=1 bash r.sh TAG layer 4 base`
- Compare: `python nc1/cmp_loop.py nc1/loopc/out/TAG.jsonl`

Use the Windows Python 3.12 install and NODE_PATH=tsmeasure/tools/node_modules.
