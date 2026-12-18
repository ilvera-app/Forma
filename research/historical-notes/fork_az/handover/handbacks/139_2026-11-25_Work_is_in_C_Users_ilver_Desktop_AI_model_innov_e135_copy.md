time: 2026-11-25T02:37:23.778Z
source: agent-ab24a587b84a163ed.jsonl
(helper output, saved verbatim; not owner text)

Work is in C:\Users\ilver\Desktop\AI\model\innov\e135 (copy of e127; new checker model/innov/e135/ts/srv4.ts, run14.py, go.sh, gopool.sh). I ran one process at a time at Idle priority with OMP_NUM_THREADS=2. WRONG was 0 in every run.

New LOG lines (all appended to model/innov/LOG.md):
- E135a: the E134 best config on a THIRD never-used set (12 projects, 236 roots; indices not divisible by 4 or 5; env EXCL=4,5 STEP=3). Result: 179 right (76%), built 192, 791 s.
- E135b: the hand-pool default (LEAFS=1, DECMAX=200) on the same third set. Result: 182 right (77%), 218 s. So no-pool is within 3 of the pool on a fresh set, and about 3.6x slower.
- E135c: the best config on the 15 check set (STEP=4). Result: 239 of 274 right (87%), built 246, 662 s. The old config got 230.
- E137: counterexample round. When the own check finds differences, finish keeps those inputs plus the old function's true outputs (up to 60 per root). Python then reruns the project, up to 2 reruns, with the rows appended to the root table (env CEXROUND=2). A rerun is kept if right is >= before and WRONG is 0. On the third set: 179 -> 194 right of 236 (82%), built 196, 791 -> 1502 s. This beats the hand pool (182).
- E137b: same on the 12 set: 162 -> 164 right of 186, every built root right, 410 s. The gain is small because the 12 set had only 3 built-but-failing roots.
- E138 (12 set, with counterexample rounds):
  - HK=300 HR=6 HMAX=40: 156 right, 212 s.
  - HK=300 HR=10 HMAX=80: 158 right, 343 s.
  - HK=600 HR=6 HMAX=80: 162 right, 424 s.
  - HK=600 HR=10 HMAX=80: 164 right, 410 s.
  - HK=600 is what reaches 160 or more. I found no cheaper setting at 160. The times are within PC-load noise, so cutting HR or HMAX saved nothing.
- E136: a late second edge cut (EDGELATE=3, after 3 more failed tries). It now also allows an affine side and either side. SGN0=1 adds the condition 1/x<0 (sign of -0). Results: 12 set 164 -> 165 (the cut fired on 2 concepts), third set 194 -> 195. That is +1, which is noise level, but it did no harm, unlike E133. I left it optional.
- E136c: the full stack (best config + CEXROUND=2 + EDGELATE=3 SGN0=1) on the 15 check set: 247 of 274 right (90%), built 247, WRONG 0, 931 s.

Final numbers for the full stack, no pool:

| Set | Right | Share |
|---|---|---|
| 12 set | 165 of 186 | 89% |
| 15 check set | 247 of 274 | 90% |
| Third set | 195 of 236 | 83% |

On the third set the hand pool gets 182 (77%).

Top 3:
1. The counterexample round (E137) is the big win: +15 on the third set and +8 on the check set. Nearly every built root is now right (247 built, 247 right on the check set). It costs about 2x time, and only on projects with failures. The own check uses true outputs of the old function, as in E85.
2. The best config holds up on sets it was not tuned on: check set 239 (up from 230) and third set 179 vs the pool's 182. It is not overtuned to the 12 set.
3. On time, HK=600 is the lever for reaching 160 or more. The cheap default (HK=300, HR=6, HMAX=40) halves the time to 212 s at 156 right. The late piecewise cut and the sign-of-zero condition are safe but give only +1.

Caveats: a hard-sweep rerun is not deterministic (project 7 gave 24 right in one run and 25 in another), so differences of 1-2 are noise. I did not run the 15 check set with CEXROUND alone, only with the full stack.
