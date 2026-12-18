time: 2026-11-23T01:26:30.312Z
source: agent-af58acb5c55d83d4a.jsonl
(helper output, saved verbatim; not owner text)

# outside2 report (toy). Folder: C:\Users\ilver\Desktop\AI\toyworld\outside2\ (outside1 not touched). Could write files; PASS_LINES.md was written before the final runs and not changed.

## 10-line summary
1. A (better questions from the OLD program's literals, neighbours, pairs, fractional/paired clock, literal read answers): seed 4: 146 right, 0 WRONG (outside1: 3 wrong). Can't 18.9% (outside1 17.2%).
2. A fresh seed 5: right 82.2%, WRONG 3 (1.7% of all, 2.0% of built = 3/151), can't 16.1%. Pass line "0 wrong on seed 5" FAILS.
3. Baseline on seed 5 (outside1 questions, same code, same two judges): 6 wrong (3.3%; 3.9% of built), right 81.7%, can't 15.0%. So the new questions halved wrong (6 to 3) and cost +1.1 points of can't.
4. Seed 4 cases #111 ("ok") and #178 ("cfg/") are no longer wrong: both are now "can't" (not "right"). #79 also "can't".
5. Seed 5 wrong cases: #58 is -0 vs 0 (p1-(p1-p1) vs p1+(p1-p1)); #106 is NaN clock + p1 true together; #150 is clock = -10 boundary (hidden literal 10 negated). None is a missing-literal case.
6. B (stateful key-value world), fresh seed 6: built 83.9%, right 83.9%, WRONG 0, can't 16.1%. 77.8% of hidden programs (140/180) really read a written value.
7. B controls (swap write with later dependent read): 600 mutants, all really differ; judge.ts 100%, judge2 100%, wish table 100% caught. Result-only judge missed 81.3%.
8. Pass lines: A1 PASS, A2 FAIL, A3 PASS, A4 PASS, A5 PASS, A6 PASS, A7 PASS. B1-B5 PASS, B6 PASS on 100% catches but the second half (order-based judge misses > 0) NOT MET (see below), B7 PASS (no wrong), B8 PASS.
9. Total wall of the 4 final runs: 846 s (14 min), 4 processes max. No leftover processes.
10. Honest limit: the 3 seed-5 wrongs are boundary cases (-0, NaN pairing, negated literal); a negated-literal and NaN-with-other-inputs question would likely catch two (PROPOSAL, not run; seed 5 is now seen).

## Tables (60 programs per bucket; judge = judge.ts OR judge2.ts)
A seed 4 (new questions)
| bucket | built | right | WRONG | can't | questions/prog |
|---|---|---|---|---|---|
| small | 93.3% | 93.3% | 0 | 6.7% | 536 |
| mid | 81.7% | 81.7% | 0 | 18.3% | 613 |
| big | 68.3% | 68.3% | 0 | 31.7% | 570 |
| ALL | 81.1% | 81.1% (146) | 0 | 18.9% | 573 |
(outside1 on seed 4: right 81.1%, wrong 3, can't 17.2%, 350 q/prog. Can't: 30 time, 4 no program.)

A seed 5 (fresh, new questions)
| bucket | built | right | WRONG | can't | q/prog |
|---|---|---|---|---|---|
| small | 98.3% | 96.7% | 1 (1.7%) | 1.7% | 621 |
| mid | 81.7% | 80.0% | 1 (1.7%) | 18.3% | 594 |
| big | 71.7% | 70.0% | 1 (1.7%) | 28.3% | 653 |
| ALL | 83.9% | 82.2% (148) | 3 (1.7%) | 16.1% | 623 |

A seed 5 baseline (old questions, OLDQ=1)
| ALL | 85.0% | 81.7% (147) | 6 (3.3%) | 15.0% | 367 |  (small 1 wrong, mid 4, big 1)

B seed 6 (stateful)
| bucket | built | right | WRONG | can't | q/prog |
|---|---|---|---|---|---|
| small | 96.7% | 96.7% | 0 | 3.3% | 565 |
| mid | 83.3% | 83.3% | 0 | 16.7% | 582 |
| big | 71.7% | 71.7% | 0 | 28.3% | 606 |
| ALL | 83.9% | 83.9% (151) | 0 | 16.1% | 584 |
Can't in B: 29 "time". Hidden programs reading a written value: 140/180.

## Wrong cases (seed 5, new questions), all looked at
- #58 small, "result only", found by judge.ts: hidden `p1-(p1-p1)`, built `p1+(p1-p1)`; differ only at p1 = -0 (result -0 vs 0). Number-sign edge, not a literal.
- #106 mid, "extra call" (built has `when p1 send`, hidden `when (p1 and c0<=c0) send`): differs only when the clock answer is NaN and p1 is true. NaN was asked at clock positions but never together with p1 = true.
- #150 big, "result only", found by judge2 only: hidden `10 <= -c0`, built `c0 < -10`; differ at clock = -10. Questions had neighbours of 10 but not of -10 (negation of a literal).
Baseline wrongs on seed 5 (old questions) were: #60 (literal "ok" compared to a read answer, extra call), #5 ("log" vs "cfg/" comparison), #77, #75, #107 (hidden `when eq("ok",p1)` missing), #150. The new questions fixed #60, #5, #77, #75, #107 (became right or can't) and not #150.

## B: stateful world (what it is)
Script = initial store (function key -> value: explicit overrides + seeded hash, missing = "") + now/send answers. write(k,v) sets the key; later read(k) returns it. Trace meaning unchanged. Hidden B programs: ~75% of reads reuse the key of an earlier write. The builder is unchanged apart from questions (read answers are set as initial values of the key the candidate reads); it works because the wish trace already contains the read answers, and the final table check runs in the stateful world.
Checks (checksB.ts seed 9): B2 400 programs: 94.5% read a written key, 93.3% see a value different from the initial store due to a write. B3 evaluator agreement 50,000 cases 0 mismatches (eff.ts vs judge.ts JS world), 15,000 cases 0 mismatches (vs judge2's own world). B6 as in line 7 above.
B6 second half NOT MET: in both worlds, swapping a write and a later read changes the ORDER of trace events, so an order-based judge also catches 100% by order. What differs: in the stateful world the swap changes a read ANSWER in 599/600 mutants; in the order-based world it changes no read answer in 600/600 (only order). So the stateful world matters for answers, not for catching this mutant. I report this as not met, not changed.

## TESTED vs PROPOSAL
- TESTED: literal/neighbour/pair/fractional-clock questions (seed 4, 5, baseline); stateful world build + judges + controls (seed 6).
- PROPOSAL (not run): add negated literals, NaN/-0 together with other literal inputs; would target all 3 seed-5 wrongs (seed 5 is now seen, needs a fresh seed 7).

## Limits
- Questions use the old program's literals only to choose questions (allowed). Questions per program rose from about 350 to about 600.
- A2 failed on seed 5, so "0 wrong" is not shown; 3/151 = 2.0% of built (limit stated for outside1 was 1%).
- Can't is mostly "time" (20 s limit, PC loaded). One dev run of B (24 programs, seed 3) and a smoke test were run before finals; no code changed after.
- judge.ts was extended (my copy) with stateful support and imports initVal from eff.ts (world definition); judge2.ts has its own world, hash and compiler (uses core1's JS printer only). Judges are tests, not proof.
- Stateful B hidden programs are mostly built from visible read answers, so B is easier than it sounds; keys must collide to matter (75% reuse).

## Files and re-run (toyworld/outside2/)
PASS_LINES.md, eff.ts (stateful World, genEffB), build.ts (new questions, hidden literals), judge.ts, judge2.ts (new extra judge), run.ts, summarize.ts, checks.ts (outside1's), checksB.ts, run.sh, final.sh, results/ (A4_, A5_, A5base_, B6_ *.jsonl/_summary.txt/_wall.txt, checksB_9.txt).
Re-run: `cd toyworld/outside2; sh final.sh` (about 14 min; env SMAX=6 CAP=300000 LIMIT=20000; OLDQ=1 for baseline; STATEFUL=1 for B); `node checksB.ts 9`; `node summarize.ts A5`.
