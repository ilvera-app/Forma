# zoomview: can a tree of vectors find what an edit must touch, without reading everything?

Toy world only (core.ts programs, x and y in 0..15, behaviour = 256 outputs). Run on this PC, CPU only, about 20 minutes for the final run (4 processes at once). Date 2026-11-22.
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Short answer
- **Blurry meaning vectors: FAIL.** They find the right function less often as the project grows: 100% at 64 functions, 87% at 4,096.
  "Every function that uses B as a part" fails badly: 30-55% found at 4,096. After edits, the edited functions get lost: 55-62% found at 4,096.
- **Sharp vectors (exact fingerprints, added up the tree): PASS on all lines.** 100% found at every size. 24-32 looks at 4,096 functions instead of 4,096 reads. Looks grow with depth, not with size. Edits update only the edited path.
- **Wrong edits accepted: 0 in all 96 runs**, for both kinds. The exact check at the end catches every wrong guess.
- So the claim holds in the toy world **only with sharp vectors**. Blur alone cannot do exact finding at scale.

## What was built [TESTED]
- **Projects:** 16, 64, 256, 1,024 and 4,096 toy functions, all with different behaviours. Modules form a tree with 4 or 8 children per node.
- **Two ways to group:** meaning (balanced k-means: modules hold functions that do similar things); random (a control).
- **Node vectors:** each node's vector is the sum of its children's vectors. Both kinds are FIXED methods; nothing is learned.
  - blur: 512 numbers. Each (cell, output) pair has a random code, and a function's vector is the sum over its 256 cells. One look reads 512 numbers.
  - sharp: a counting sketch. Each exact behaviour adds +1 at 4 hashed spots. One look reads 4 numbers. "All 4 spots above zero" = "maybe inside". It cannot miss; it can only raise false alarms.
- **Two edit wishes:** Task A: "the function that behaves like B must now behave like B'" (one target). Task B: "every function that uses behaviour B as a part" (a sub-piece with the same 256 outputs; 1 to 600+ targets).
- **Finding:** start at the root, look only at the children of the current nodes, keep the best (beam), go down. At the leaves the exact contract confirms or rejects. A second evaluator (plain Python loops) re-checks every accepted target. Python contracts match core.ts on 300 of 300 functions (check_core.ts).
- **Drift:** 100 random edits per project; each target found by zooming, then changed; only the leaf and its ancestors updated; compared to a full recompute; finding measured again.

## Results (grouping = meaning, mean of 3 seeds)
| branching | functions | depth | blur A found (beam 4) | blur looks | sharp A found | sharp looks | blur B found | sharp B found | sharp B looks |
|---|---|---|---|---|---|---|---|---|---|
| 4 | 16 | 2 | 100% | 20 | 100% | 8 | 90% | 100% | 9 |
| 4 | 64 | 3 | 100% | 36 | 100% | 12 | 73% | 100% | 17 |
| 4 | 256 | 4 | 99.2% | 52 | 100% | 16 | 64% | 100% | 25 |
| 4 | 1,024 | 5 | 94.0% | 68 | 100% | 20 | 48% | 100% | 35 |
| 4 | 4,096 | 6 | 86.7% | 84 | 100% | 24 | 31% | 100% | 55 |
| 8 | 64 | 2 | 100% | 40 | 100% | 16 | 79% | 100% | 22 |
| 8 | 512 | 3 | 97.8% | 72 | 100% | 24 | 61% | 100% | 41 |
| 8 | 4,096 | 4 | 86.7% | 104 | 100% | 32 | 55% | 100% | 67 |

- Blur with a wider beam at 4,096 (branching 8): beam 1/2/4/8/16 -> 62/75/87/97/100% found; looks 32 at beam 1, 328 at beam 16.
- Blur task B at 4,096: 1,333-1,524 looks and 344-380 exact checks per wish, still misses about half.
- Sharp false alarms: exact checks per lookup 1.0 for task A; for task B equal to the number of true targets.
- Numbers read per task A lookup at 4,096 (b=8): brute force 1,048,576; blur about 53,600; sharp 384.
- Random grouping (control): blur drops to 23-27% at 4,096 (beam 4); sharp unchanged 100%.

Drift after 100 edits (task A: all queries before -> after, then edited functions only):
| | 64 fns | 4,096 fns (b=4) | 4,096 fns (b=8) |
|---|---|---|---|
| nodes updated per edit | 4 of 85 (depth+1) | 7 of 5,461 | 5 of 4,681 |
| blur: before -> after, edited | 100 -> 99.5, 99.4 | 86.7 -> 85.7, **55.5** | 86.7 -> 86.3, **62.1** |
| sharp: before -> after, edited | 100 -> 100, 100 | 100 -> 100, 100 | 100 -> 100, 100 |

- Path-only updates equal a full recompute: sharp exactly equal in every run; blur differs by at most 0.00055 (rounding).
- Why blur loses edited functions: the vector is right, but the function sits in a module built for its OLD meaning. The tree goes stale.

## Pass lines (PASS_LINES.md, written before the final run, not changed)
| line | blur b=4 | blur b=8 | sharp b=4 | sharp b=8 |
|---|---|---|---|---|
| P1 accuracy at 4,096 within 5 points of 64 | FAIL (100 -> 86.7) | FAIL (100 -> 86.7) | PASS | PASS |
| P2 at least 95% at every size | FAIL | FAIL | PASS | PASS |
| P3 looks grow like depth, at most 5% of brute force | PASS (84) | FAIL (104 > limit 100) | PASS (24) | PASS (32) |
| P4 zero wrong edits accepted | PASS | PASS | PASS | PASS |
| P5 task B kept and at least 95% | FAIL (31-90%) | FAIL (55-79%) | PASS | PASS |
| P6 drift cost = depth+1, equal to recompute | PASS | PASS | PASS | PASS |
| P7 drift accuracy kept | FAIL (edited 55.5%) | FAIL (edited 62.1%) | PASS | PASS |
| **overall** | **FAIL** | **FAIL** | **PASS** | **PASS** |

## Real examples looked at (examples.txt, 4,096 functions, branching 8)
- Wish B = outputs 2, 4, 6, 8, ...: blur beam 1 at level 3 best child 0.907 vs second 0.898, went the wrong way; exact check REJECTED (visible miss). Blur beam 4: found in 104 looks. Sharp: 32 looks, 1 exact check.
- Wish B = all zeros on the first row: blur scores near the root weak (0.29 vs 0.18, then 0.25 vs 0.24); wrong leaf, rejected.
- Blur scores by level: top only 0.25-0.6 (one module of 512 functions mixes too much); near leaves the right one reaches 1.000.
- Task B, part x times x, 1 true user: blur 896 looks, 51 exact checks, found 0. Sharp 32 looks, 1 check, found it.

## TESTED vs PROPOSAL
- [TESTED] Sharp fingerprints summed up a tree: 100% correct for finding one exact target or all users of an exact part; looks grow like depth (12 -> 24 as depth 3 -> 6); holds after 100 edits touching only depth+1 nodes.
- [TESTED] Blurry meaning vectors alone get worse as the project grows and lose edited functions. Wider beam helps but costs looks.
- [TESTED] The exact check stops every wrong edit. A bad vector costs looks or a visible miss, never a wrong edit.
- [PROPOSAL] Each node keeps TWO vectors: sharp for "exactly this" (finding, edits), blurry for "something like this" (fuzzy wishes, taste, similar code). Blur needs re-homing of edited functions (cost about depth).
- [PROPOSAL] A learned encoder might make blur better. Not tried; fixed methods only.

## Honest limits
- Sharp vectors are not blurry: only "is this EXACT behaviour inside?".
- Sharp is a known idea (Bloom-filter-like count trees, e.g. Sequence Bloom Trees in genomics). Its "never misses" is by construction; the test shows its cost and false-alarm rate.
- Sharp storage about 1,360-1,900 numbers per function at 4,096 (grows with depth; top nodes up to 131,072 numbers, one look reads 4). Blur about 1,170-1,365 per function.
- Toy contracts are 256-number tables, so "exact" is easy. Real code needs symbolic contracts. Not tested.
- "Uses B as a part" = a sub-piece with the same 256 outputs, not real function calls.
- Narrow setup: balanced tree built once, edits never move functions, wishes always name an exact B, 3 seeds, one generator. Task B wishes mostly have few users (1.6-7.8 average, up to 671).
- One change after writing pass lines, before the final run: removed the task B cap of 64 nodes per level (pass lines say "no cap").
- Dev runs (seed 101) shaped the design: they showed blur failing, which is why the sharp kind was added before the pass lines were written.

## Files (toyworld/zoomview/)
zv.py, run.py, analyze.py (analysis.txt), examples.py + examples.txt, check_core.ts + check_exprs.json, PASS_LINES.md, final_{meaning,random}_{blur,sharp}.json/.log, dev1-3.json.
Re-run: `python run.py final_meaning_sharp.json 1,2,3 --drift 16:4:meaning:sharp 64:4:meaning:sharp ... 4096:8:meaning:sharp`, same for the other three configs, then `python analyze.py`.
