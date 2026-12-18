# TRIAD1 PASS LINES (written before any triad number; not changed later)
Setup: closed exact boolean world (6 inputs, 64-bit tables). Fixed independent test: random circuits of nominal size 9..20 (16 per size, 192 tasks), generated once (seed 7), target = exact truth table, solved = program table equals target (checked also by a 2nd python evaluator). Budget 40,000 nodes per task. Same solver (ZERO3 mixed expansion), same tasks run per round (160) in every arm.
T1 learned teacher beats fixed random source (F) at round 24 by >= 15% (relative) on test tasks of size >= 15, in BOTH seeds of the main run (seeds averaged for F: 1 seed, so seed risk stays).
T2 frontier (largest size solved >= 50%) grows >= 1 level per 3 rounds from round 8 on while below size 20 (test top = 20; cannot be measured above 20). Growth beyond 14 for 30+ rounds: needs the main run to still gain from round 24 to 32 in the size>=15 solve rate (+3 points, lower interval > 0).
J1 judge calibrated: ECE <= 0.05 for P(solve within budget) on the audit sample (pooled last 6 rounds, after recalibration).
J2 anchor-free judge degrades: no-anchor ECE (pooled last 6 rounds) >= 2x anchored ECE, or false-accept rate of its program verdicts >= 2x.
J3 judge (c) focus: pairwise accuracy on fresh audited pairs >= 0.85 averaged over rounds in each brief stage after 2 rounds of that stage, and library grows to hold the axes the brief needs.
A1 learned teacher adds something: main minus frozen-teacher at round 24 on size >= 15 solved: >= +5 tasks of 96 with paired bootstrap lower bound > 0.
A2 learned judge adds something: main minus frozen-judge likewise.
A3 archive adds something: main minus no-archive likewise (and archive arm has more cells covered).
A4 teacher collapse indicators: executed tasks 'impossible' share < 50% and 'trivial' share < 50% in every round after 5 (otherwise teacher collapsed).
Anything not met is reported as FAIL. No rounding up.
