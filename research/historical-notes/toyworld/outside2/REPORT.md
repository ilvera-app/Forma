# outside2: better questions + stateful world (toy, 2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. A (questions from the OLD program's literals, neighbours, pairs, fractional/paired clock, literal read answers): seed 4: 146 right, 0 WRONG (outside1: 3 wrong); can't 18.9% (outside1 17.2%).
2. A fresh seed 5: right 82.2%, WRONG 3 (2.0% of built), can't 16.1%. Pass line "0 wrong on seed 5" FAILS.
3. Baseline on seed 5 (outside1 questions, same judges): 6 wrong (3.9% of built). New questions halved wrong (6 -> 3), +1.1 points can't.
4. Seed 4 #111 ("ok") and #178 ("cfg/") no longer wrong: now "can't" (not right).
5. Seed 5 wrong cases: #58 -0 vs 0 (p1-(p1-p1) vs p1+(p1-p1)); #106 NaN clock together with p1 true; #150 clock = -10 (hidden literal 10 negated). None is a missing-literal case.
6. B (stateful key-value world: write changes a later read), fresh seed 6: built 83.9%, right 83.9%, WRONG 0, can't 16.1%. 140/180 hidden programs really read a written value.
7. B controls (swap a write with a later dependent read): 600 mutants; both judges and the wish table 100% caught; result-only judge missed 81.3%.
8. Pass lines: A1 PASS, A2 FAIL, A3-A7 PASS; B1-B5 PASS, B6 first half PASS / second half NOT MET (an order-based judge also catches the swap by order), B7 PASS, B8 PASS.
9. 4 final runs 14 min wall, at most 4 processes, no leftovers.
10. The 3 seed-5 wrongs are boundary cases (-0, NaN pairing, negated literal). PROPOSAL: negated literals and NaN/-0 together with other literal inputs (needs a fresh seed 7).

## Tables (60 programs per bucket)
A seed 4: small 93.3% right, mid 81.7%, big 68.3%; ALL 81.1% right, 0 wrong, 18.9% can't, 573 questions/program.
A seed 5: small 96.7% right (1 wrong), mid 80.0% (1), big 70.0% (1); ALL 82.2% right, 3 wrong, 16.1% can't, 623 q/prog.
A seed 5 baseline (old questions): 81.7% right, 6 wrong, 15.0% can't, 367 q/prog.
B seed 6: small 96.7%, mid 83.3%, big 71.7%; ALL 83.9% right, 0 wrong, 16.1% can't (29 "time").

## Wrong cases (seed 5)
#58 small result-only (-0); #106 mid extra call (`when p1 send` vs `when (p1 and c0<=c0) send`: differs only for NaN clock with p1 true); #150 big result-only (`10 <= -c0` vs `c0 < -10` at clock -10). Baseline wrongs #60, #5, #77, #75, #107 fixed (right or can't), #150 not.

## B details
Script = initial store (overrides + seeded hash) + now/send answers. Checks: 94.5% of 400 programs read a written key; evaluator agreement 50,000 + 15,000 cases, 0 mismatches. In the stateful world the swap changes a read ANSWER in 599/600 mutants; in the order world only the order.

## Limits
Questions use the old program's literals only to choose questions. Questions rose from about 350 to about 600 per program. Can't mostly "time" (20 s, loaded PC). Judges are tests, not proof. B programs mostly built from visible read answers (keys must collide to matter).

## Files and re-run (toyworld/outside2/)
PASS_LINES.md, eff.ts, build.ts, judge.ts, judge2.ts, run.ts, summarize.ts, checks.ts, checksB.ts, run.sh, final.sh, results/. `sh final.sh` (about 14 min); `node checksB.ts 9`; `node summarize.ts A5`.
