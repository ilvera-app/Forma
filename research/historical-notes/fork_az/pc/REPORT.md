# PC REPORT: Path C, start from zero (2026-12-07)
Pass lines were written first (PASS_LINES.md). Code: enum.c (engine), lib.py (concepts), loop.py (curriculum), evalsys.py/run_eval.py (test), analysis.py, classify.py, heldout.py. Results: res_*.json, libs_*.json, logs.

## Short answer
From zero, the system learns only small, trivial concepts (36 of 36 are 2-3 op combos, e.g. "not of an add"). It does NOT reach the hard bit tricks (popcount, reverse, clamp, med3 stay out of reach). It beats plain enumeration on random held-out hard tasks, and beats a random library on those, but NOT on the real bit-trick tasks. Main pass line FAILS.

## Set-up (short)
Only the 14 primitives + leaves (same as t2). Worlds U6, U8, B4, T3 (40 tasks). Concept = pattern with up to 2 holes, body 2-5 ops, costs 1 step. Curriculum: random programs (primitives + concepts) -> exact gate (new behaviour, needs >= 3 steps, solved by the current system) -> every 3 concepts per round chosen by compression, accepted only if it shortens held-out solved tasks. 4 rounds, 3 seeds. Test: equal candidate budget and memory cap for all systems (U6 400M/10M vectors, U8 and B4 300M/8M, T3 200M/4M). Held-out set: 107 random U6 tasks, CERTIFIED to need >= 5 ops (plain full 4-op search finds none). Strict "solved" = exact table + wide check + masked-shift check. Plain solves 23 of 40 strictly; U = the other 17.
Change after seeing numbers (equal for all systems): the first run used smaller memory caps and the library systems hit the memory wall in U8/B4/T3. After the coordinator allowed more RAM I raised caps and RE-RAN every system (plain, textbook, learned, random). Old numbers are in oldcap/. No pass line changed.

## Pass-line table
| Line | Needed | Got | Result |
|---|---|---|---|
| PC-0 early kill (round 1 gives a new reachable certified task) | >= 1 | round-1 library (3 concepts) solved 10 of 107; plain 0 | PASS |
| PC-1 hard tasks of U solved after >= 3 rounds, all 3 seeds | min >= 3 | 1, 2, 1 (absdu; absdu+ispow2; absdu) | FAIL |
| PC-2 learned vs plain on held-out certified tasks, 3/3 seeds | >= 1.5x, > 0 | 19, 19, 19 vs 0 | PASS |
| PC-3 learned vs random library | held mean > random mean + 2 sd AND U mean >= random + 1 | held 19.0 vs 10.0 (sd 3.6, 9 libs; bound 17.2) = ok. U: 1.33 vs 1.00 (needs 2.0) | FAIL (second half) |
| PC-4 ladder: a band where plain < 10% and learned >= 30%, 3/3 seeds | yes | plain 0% everywhere; best learned band 8/32 = 25% (band 11-12), others 15-25% | FAIL |
| PC-5 textbook vs learned (no line) | numbers | textbook: 3 of U (absdu, invgray, parity), held 9/107. learned: 1-2 of U, held 19 | info |
| PC-6 honesty: concepts | list | 36 concepts over 3 seeds: 35 have 2-op bodies, 1 has 3 ops (but equals a 2-op function). ALL 36 are trivial composites (no helper beyond "not/neg of one op", "x+x+y", ...). Zero non-trivial new concepts. | all trivial |

## Held-out ladder (solved / total, band = witness size of random task)
| System | 5-6 (14) | 7-8 (20) | 9-10 (41) | 11-12 (32) | all (107) |
|---|---|---|---|---|---|
| Plain | 0 | 0 | 0 | 0 | 0 |
| Learned s1/s2/s3 | 3/2/3 | 4/5/4 | 4/5/5 | 8/7/7 | 19/19/19 |
| Random library (9 libs, mean) | 0.9 | 1.3 | 3.7 | 4.1 | 10.0 (range 3-15) |
| Textbook | 2 | 2 | 3 | 2 | 9 |
Whole 40-task set (strict): plain 23, learned 23/24/23, random 22-25 (mean about 23), textbook 24. Learned loses 1 task that plain solved (one task each seed) because the library multiplies the search.
Tasks of U ever solved: absdu (learned 3/3, random 5/9), ispow2 (learned s2, random 2/9), parity and invgray (textbook; and ONE random draw that by chance contained the "x xor (x shr k)" fold, which learned never found), selnz (random 1). popcount, reverse, rev, clp2, flp2, clamp, med3, abs/sign (width artefacts) not solved by anyone.

## What this means (plain)
- The gain on random held-out tasks is real (exact, certified) but it is mostly "more building blocks per step": learned concepts are 2-op combos, i.e. extra operations at cost 1. A random library of the same size gives about half that gain; the learned one picks the combos that random tasks use most. This is the same shape as e3 (learned ~ random), just a weaker win here on tasks drawn from the same random source.
- It does not transfer to the real bit tricks: the curriculum is random programs, so the common pieces are random pairs. The pieces that matter (x^(x>>k) fold, x&(x-1)) never won the count. Textbook library solves more of U than learned.
- Early kill did not trigger; the main line (PC-1) fails.

## Exploratory (after seeing numbers, NOT pass-line evidence)
Variant "big": only concepts with body >= 3 ops (seed 1, one run). It learned long random bodies, gains tiny (3-6 steps), results: 25 of 40 strict, U 2 (absdu, ispow2), held 7/107. Not better.

## Honest limits
- Held-out tasks come from the same random-program source as the curriculum; "learned beats plain/random" there is a toy result.
- Text and list primitives were NOT done (numbers/bits only).
- Learned concepts limited to <= 2 holes (no 3-hole select/bsel/popcount-step); a proposal, not tested, is 3-hole concepts and mining recurring pieces of the engine's own cheap function set instead of random task trees.
- Run-time "fingerprint" learning is only used for commutativity of every op (probed at start, halves binary candidates); no further guidance tested.
- Train/val split uses Python string hash (differs per run); curriculum not bit-reproducible, held-out/eval are.
- Equal budget means equal candidates and memory cap; libraries hit the cap at level 3 in U8/B4/T3 for some libs (still equal rules for all).
- All numbers from my scripts; table equality of every solution asserted; held-out solutions not hand-inspected beyond parity/invgray/ispow2/absdu.

## Verdict (one line)
From zero the system learns only trivial 2-op concepts: it beats plain and random on random hard tasks (19 vs 0 vs 10) but solves only 1-2 of the 17 real hard bit-trick tasks (need 3), so the main pass line fails.

## 3 best next ideas
1. Mine concepts from the engine's own set of cheap functions (what recurs as sub-results among all functions of <= 3 ops) instead of random task solutions; allow 3 holes.
2. Make the gate choose tasks with real structure (reuse of one sub-part twice), since the random curriculum yields only pair concepts.
3. Add a concept-cost (branching) penalty and weight bodies by size, then test again against the random-library control with more draws.

## Drop this line if
A structured curriculum plus 3-hole concepts still gives no more of the 17 hard tasks than a random library does.
