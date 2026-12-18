# E7a: do best questions help rebuild held-out real functions? (2026-12-06/07)

## Short answer
NO GAIN. Early kill line was hit and I stopped: adaptive at k=5 (32 rebuilt of 120) is NOT above fixed at k=5 (34 of 120).
A1 and A2 were not run (kill rule). Verdict: FAIL. Not rounded into anything else.

## Setup (pass lines in PASS_LINES.md, written before any rebuild number)
Same task as night2/b with the strict exclusions of night3/b (relatives, same author/repo, shared deps removed), same memory (2,447 functions),
same BUILD search (chains + glue + quilts + vote), same unseen test inputs, same REBUILT rule. 120 targets (first 120 of the 240 by random rank), rows from the 631 example inputs.
Adaptive: one row at a time, pick the row that splits the best-scoring candidates most evenly; answer from the hidden target. Start = all memory functions;
after 4, 9, 14 rows the BUILD search adds its chains/glue/quilts (up to 300). Random = seeded rows. Shuffled = the adaptive rows of a different target.
Code: search_a.js (sandbox as before: node --permission, no writes/children, cleared env), pcommon.py, build_tasks.py, t_traj.py, t_eval.py, score_pa.py. Results: traj.jsonl (adaptive row lists), ev5.jsonl, ev5b.jsonl.

## Numbers, k = 5, 120 targets, BUILD rebuilt
| arm | rebuilt | NN only (finding) |
|---|---|---|
| fixed (night2/b rows) | 34 (28.3%) | 32 |
| adaptive | 32 (26.7%) | 31 |
| random rows | 29 (24.2%) | 27 |
| shuffled control | 30 (25.0%) | 26 |
Paired, 95% range over libraries: adaptive - fixed = -1.7 points (-5.1..+1.6); random - fixed = -4.2 (-7.8..-0.9); shuffled - fixed = -3.3 (-7.2..0.0).
Adaptive - random = +2.5 points (3 targets of 120): small, inside noise; adaptive - shuffled = +1.7.
Control check: shuffled (30) vs random (29) is +0.8 points (line: <= +2): ok, the test is not broken.
- Pass lines: EARLY KILL (adaptive k=5 <= fixed k=5): TRIGGERED (32 <= 34). A1, A2: not run. Overall FAIL.

## Why (what limits it)
- The fixed rows are not neutral: night2/b picks half of them "informative", using the TARGET's answers. That is a gift random and adaptive do not get. It is worth about 4 points over random rows here. Adaptive recovers most of it (random 29, adaptive 32, fixed 34) with no peeking at the target, but does not pass it. So adaptive is better than random, about as good as a fixed hand-picked list.
- No candidate close to the target: in t3 the target was IN the pool (2.6 questions to find it). Here the target is held out. Only 50 of 120 targets had ANY memory piece (or glue program) that matches the target on all 631 row inputs, and "rebuilt" needs the same on the unseen test inputs too. For the other targets, questions have nothing to narrow down: all candidates miss the first answer, ties stay tied, rows keep splitting the whole memory but nothing gets close.
- Finding versus building: at k=5 the only BUILD-only success (BUILD yes, NN no) is the same in all arms (fixed, adaptive, random): "/" + x, a trivial constant-text glue (target 56). So all differences between arms are "finding" (single memory piece), none are real building. No real build-only win to hand check.
- Consistent with night2/b ("number of examples hardly matters") and night3/b (extra questions on ties 60 -> 66 of 240 at most): the wall is memory coverage, not which rows are asked.

## Limits (honest)
- Only k=5 was run for all arms, 120 targets. k=10 and k=20 not run (kill rule). A larger k might help adaptive, but night2/b says k hardly matters, so I do not expect a pass; it is untested.
- One random draw; adaptive tie-breaks seeded. 120 targets: paired error bar about +-3 points, so -1.7 is "no difference", not "worse".
- Candidate set is my choice (best-scoring set, level-1 pieces + search programs at 3 refills). Another set (e.g. weighting by misses) might change things; untested.
- One run crashed in my runner (my own bug in parsing a log line); fixed, resumed, finished results kept. 
- Same one-text-input functions only. Fixed-arm numbers differ slightly from old reports because exclusions are strict.
- Not checked: that fixed k=5 here equals night2/b k=5 numbers (strict exclusions, so not expected to). I did check my refactored search on 4 k=20 targets: same numbers as night3/b.

## Safety
Third-party code only under node --permission (no writes/child processes, env cleared, network modules blocked). One process at a time, Idle priority, node RSS <= 650 MB. Outputs 1.4 MB. Disk C 110 GB free. No change to e2e/, pv4/, night*/, Lean. My processes are finished; the other node processes on the PC are not mine.

## Next (proposals, untested)
1. Skip questions; grow memory (night3/b growth curve) or pick among fit-all pieces with a few ties-only questions (60 -> 66).
2. Pair-aimed questions (t3 idea 1) only after twins remain.
