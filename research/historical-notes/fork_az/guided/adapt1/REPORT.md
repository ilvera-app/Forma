# ADAPT1 REPORT (2026-12-09). Memory that changes while it thinks (test-time adaptation). Short, plain words.
Pass lines: PASS_LINES.md (written before any number).

## One line
It does NOT work. While solving one task, training the last layer of the guide on "hits" (verified sub-results) gave +2..+6 of 60 on the weak guide (below the +10 line, and shuffled fake hits gave the same or more), and it made the strong guide WORSE (-11 to -34 of 120). One cheap control beat everything: a fixed bonus for Hamming distance to the target (no learning) gave +17..+24 of 60 on the weak guide and +6/+7 of 120 on the strong guide. Dropped.

## What was built (fork_az/guided/adapt1/; zero3 engine copied, nothing else changed)
- ttt.py: same exact search as zero3 (checked: same node counts and solved tasks as zs.search), plus: every k nodes a small update, then the open frontier is re-scored. The adapter = 65 numbers (last layer weights + bias of the policy output). Hidden layer cached per node, so re-scoring is cheap. Reset after each task (or kept, in the carry test).
- Hits (my proposal, not proven): the 6 stored values closest in Hamming distance to the target, plus all sub-terms they are built from. Negatives: random other stored values.
- Guides: EARLY = zero3 F0 round-1 net (weak). LATE = zero3 F0 round-24 net. The round-8 net was never saved, so EARLY stands in for "early round".
- Sets: E = 60 tasks of sizes 9-11 (EARLY guide), L = all 120 tasks of size 13-14 (LATE guide). 60,000 nodes each. 2 seeds. Seed changes the task draw on E and the adapter random draws; on L the tasks are the same, so L seed 1 is a repeat, not new evidence. Every solution re-checked by the independent judge: 0 bad everywhere.
- Arms: frozen, TTT true hits (k = 2k/5k/10k, small and large step), TTT shuffled hits (control), TTT surprise (bigger step when a hit had a low guide score), DIST (guide + fixed Hamming-distance-to-target bonus, no learning), KNN (cheap variant: bonus for closeness to the hit values), TTT + DIST, carry-over.
- Grid was run on seed 0 and seed 1 both (no separate confirmation split, so "best arm" picks are slightly optimistic; they still fail).

## Numbers (solved; paired bootstrap interval vs frozen). Full table: analysis.txt
Set E (60 tasks, weak guide). Frozen: 12 (seed 0), 10 (seed 1).
| arm | seed 0 | seed 1 |
|---|---|---|
| TTT true, k5000 big step | +2 [-4,+8] | +6 [+1,+12] |
| TTT true, k2000 big step | +2 [-4,+7] | +6 [0,+12] |
| TTT true, k10000 | 0 [-5,+5] | +4 [-1,+9] |
| TTT shuffled hits (control) | +8 [+1,+15] | +8 [+2,+15] |
| TTT surprise | -1 [-5,+3] | +5 [0,+10] |
| KNN cheap variant (k5000, beta 0.3) | +8 [0,+15] | +14 [+7,+21] |
| DIST bonus 0.1 (no learning) | +20 [+11,+28] | +24 [+15,+32] |
| DIST bonus 0.2 | +22 [+13,+31] | +23 [+15,+31] |
| TTT true + DIST 0.1 (k10000) | +13 [+5,+21] | +18 [+10,+26] |
| TTT shuffled + DIST 0.1 | +13 [+6,+20] | +17 [+10,+25] |

Set L (120 tasks size 13-14, strong guide). Frozen 91 (44 + 47). Both seeds nearly identical:
- TTT true: -11 [-20,-2] (k10000 small step, best) down to -32 (k5000 big step). All TTT-true arms below frozen, all intervals below 0.
- TTT shuffled: -55. KNN: -9 .. -29. TTT surprise: -12/-14. TTT + DIST: -2 .. -19.
- DIST bonus 0.1: +7 [-2,+16] (98 of 120); 0.05: +6; 0.2: +2; 0.3: -3. A fixed bonus is the only thing that is not worse.

## Pass lines
- P1 (best TTT true >= +10 of 60 on E, lower bound > 0, both seeds): FAIL. Best +2 / +6 (lower bounds -4 / +1). With the DIST bonus added it reaches +13/+18 but see P3.
- P2 (same arm >= frozen on L): FAIL, -11 to -34 on every true arm.
- P3 (true beats shuffled by >= +5): FAIL. Shuffled gave +8/+8 alone and the same as true with DIST (+13/+17 vs +13/+18). The gain on the weak guide does NOT come from the hits; a random nudge of the last layer helps the weak net a bit, and on the strong net random nudges ruin it (-55).
- P4 cost: adaptation takes 25-60% of the wall time (heap rebuild + updates): about 7-13 microseconds per node vs 4-5 for frozen (1.5-3x), 20-30 for KNN at k 2000 (5x). So it eats a real share of any time budget. At equal nodes (as asked) it is still worse.
- P5 carry-over (adapter kept across tasks, weak guide, 60 tasks): carry 17/19 (seed 0) and 21/23 (seed 1) vs frozen 12/10 and reset 12-14/14-18. Looks like a gain, BUT the shuffled-hit carry control gives 25/24 and 21/28: as good or better. So not from hits. Forgetting: after carrying, tasks of the next size band (size 12, frozen 0 of 30) rise to 2-5 true / 0-2 shuf; strong guide carried through size 13-14 (carry 76-82 vs frozen 91, reset 74): on earlier band size 9-10 carried adapter 29-30 vs 29 without: no forgetting seen, but also nothing learned that helps; the adapter itself hurts the 13-14 tasks.
- DROP line (best TTT true gain < +3 on E in either seed): hit in seed 0 (+2). Stopped as written.

## What hits look like (examples.py, EARLY guide, size 10 tasks)
Hits are mostly big near-miss programs (e.g. 40+ ops, Hamming distance 4-12 of 64 from the target) that the guide ALREADY scores high (mean rank of hits among all stored values about 85-95 percent). So there is little surprise to learn from; the update mostly pushes up "big and close-looking" values, which is what the guide already likes. Best distance often stops improving after 20k nodes (stuck at 4, 6 or 9 for the whole run). Adapter size grows (|dw| 1-7), which is what damages the strong net.

## Why (guesses, not tested)
1. Distance is the only signal in a hit, and it is already inside the guide features and cheaper as a fixed bonus.
2. Last-layer logistic steps on ~40 positives pull the policy away from what 24 rounds of training learned; the strong guide has nothing to gain.
3. The cheap rerank by distance to the nearest hit (KNN) helps the weak guide a bit but not more than distance to the target itself.

## Limits
One trained net family (zero3 F0, one seed of training). Round-8 net missing. L seeds are repeats of the same tasks. Hit definition is one proposal; other sub-goal definitions (e.g. "value that makes xor with target a stored value") not tried. Only last-layer adaptation tried (no fine-tuning of deeper layers, no Hebbian memory). C engine zero5 not needed (python was already ~1 s per task). Time per node measured under other load on the PC, so only ratios are meaningful.

## Files
PASS_LINES.md, ttt.py (engine + adapter), run1.py (grid), run2.py (carry-over), examples.py, analyze1.py, analysis.txt (all numbers), res_*.json (per task results), log_*.txt, carry_*.json, nets.npz (EARLY/LATE nets), test600.pkl. Lane scripts are throwaway.
