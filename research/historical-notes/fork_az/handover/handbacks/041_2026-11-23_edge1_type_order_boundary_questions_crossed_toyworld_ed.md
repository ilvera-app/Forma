time: 2026-11-23T18:54:48.198Z
source: agent-ade13f713d2f18c0c.jsonl
(helper output, saved verbatim; not owner text)

# edge1: type-order boundary questions, crossed (toyworld/edge1/, 2026-11-23)
(Written by a helper agent; main session saves it as toyworld/edge1/REPORT.md. PASS_LINES.md was written before the final runs and was not changed. Existing folders untouched; everything is in toyworld/edge1/.)

## Summary
1. Idea built as one module (edgegen.ts): for every literal in the old program AND the candidate, ask at the value and its neighbours in that type's order, then CROSS those with boundary values of all other inputs (pairs, triples), under a fixed budget (about 500 extra questions per round).
2. Numbers: x, -x, nextUp, nextDown, -nextUp, -nextDown, plus -0, NaN, +-Infinity, 0, +-1, +-0.5. Strings (UTF-16 order): s, s+"\u0000", s with last char -1 / +1 (with tail), s minus first/last char, plus "", "\u0000", "\u0001", " ", "\u001f", "\uffff".
3. Slots crossed: every parameter, every clock answer, read answer and send answer (outside2), every number/string place inside lists and records (core1 world).
4. The 3 known outside2 wrong cases (seed 5 #58, #106, #150): now right. The scale1 wrong program (test_1-25), models W2D3 and W2D2: now right.
5. Found a plain bug on the way: outside2 used a Set for number inputs, and a Set treats 0 and -0 as one value, so -0 was never asked (case #58). Fixed in the edge version.
6. First version (v1, pass-line runs) did NOT reach WRONG 0: outside2 seed 5 gives 1 wrong (new case #46) and seed 7 gives 1 wrong (#176). Both are the same family: a string LENGTH next to a number literal (slice(p1,0,10) on a 15-char string; sat(s,10)). Type order of strings has a size axis that v1 did not use.
7. v2 (post-hoc, after seeing those two) adds that size axis (strings of length c-1, c, c+1 for every whole-number literal c, and of each string literal's length). v2: WRONG 0 on seed 5 (all 180), seed 7 (180, no longer fresh), and fresh seed 8 (180; before: 2 wrong). v2 is NOT a pass-line result.
8. core1_fix2 pipeline: Q6 (before) and Q7 (after) both WRONG 0 on fresh seeds 6 and 7, identical built programs. The new questions added nothing there (Q6 was already clean), cost +9% questions.
9. Pass lines: L1 PASS, L2 FAIL, L3 FAIL (outside2 seed 7, by 1.1 points), L4 PASS, L5 PASS, L6 PASS.
10. Honest verdict: crossing type-order boundaries fixes the three known families (control char, NaN/-0, negated literal) in one general mechanism. v1 missed a fourth edge (length vs number literal). v2 closes it on 540 programs, but only seed 8 is fresh for it (one seed, 0 wrong is not proof).

## Tables
Built = % built of all programs; wrong = WRONG count (of built); q = oracle questions per program (mean). 180 programs per run unless noted.

| run | before built | before wrong | before q | after (v1) built | after wrong | after q | q ratio |
|---|---|---|---|---|---|---|---|
| core1_fix2 seed 6 (Q6 -> Q7) | 71.1% | 0/128 | 3203 | 71.1% | 0/128 | 3510 | 1.10 |
| core1_fix2 seed 7 (Q6 -> Q7) | 71.1% | 0/128 | 3184 | 71.1% | 0/128 | 3458 | 1.09 |
| outside2 A seed 5 | 84.4% | 3/152 | 627 | 84.4% | 1/152 (#46) | 1055 | 1.68 |
| outside2 A seed 6 | 84.4% | 0/152 | 623 | 85.0% | 0/153 | 1055 | 1.69 |
| outside2 A seed 7 | 82.2% | 2/148 (#41, #176) | 614 | 81.1% | 1/146 (#176) | 1006 | 1.64 |
| scale1 big 40, W2D3 | 15.0% (6) | 1 (test_1-25) | 4679 | 15.0% (6) | 0 | 4732 | 1.01 |
| scale1 test_1-25, W2D2 | (wrong in scale1 run) | 1 | - | built, right | 0 | 5511 | - |
| outside2 known 3 (#58, #106, #150), seed 5 | built, all WRONG | 3 | 619 / 573 / 991 | built, all right | 0 | 1299 / 1834 / 2503 (budget 500) | 2.1 / 3.2 / 2.5 |

v2 (post-hoc), outside2 A:
| seed | before built / wrong / q | v2 built | v2 wrong | v2 q | ratio |
|---|---|---|---|---|---|
| 5 | 84.4% / 3 / 627 | 84.4% | 0/152 | 1053 | 1.68 |
| 7 | 82.2% / 2 / 614 | 80.6% | 0/145 | 1009 | 1.64 |
| 8 (fresh, only run once) | 81.1% / 2 / 617 | 81.1% | 0/146 | 1018 | 1.65 |

core1_fix2 by size (seed 6 -> same for Q6 and Q7): small 98.3%, mid 68.3%, big 46.7% built; seed 7: 98.3 / 63.3 / 51.7. Q7 big-bucket mean time rose from 5.4 s to 15.4 s per program (more questions to run on big candidates), built unchanged.

## Pass lines (written before the final runs)
- L1 counts add up, 0 built programs fail own answers: PASS (core1 own-wish fails 0; scale1 ownFail 0; outside2 builder checks its table).
- L2 WRONG 0 on the 3 known cases, scale1 case, and both fresh seeds 6 and 7 of C and O: FAIL. Known cases and scale1 case: right. C seeds 6, 7: 0. O seed 6: 0. O seed 7: 1 wrong (#176). (Also seed 5 whole: 1 wrong, #46.)
- L3 built rate not lower by more than 1 point: FAIL on O seed 7 (82.2% -> 81.1%, -1.1; 2 programs, both "time" cant, 20 s wall limit on a loaded PC). PASS on C6, C7, O5 (84.4 = 84.4), O6, S.
- L4 questions at most 3x: PASS on all six (1.01x to 1.69x). Per single known hard case up to 3.2x (mid #106), not a mean.
- L5 every remaining WRONG listed: PASS (below).
- L6 at most 2 processes, none left: PASS (checked, none left).

## Every remaining WRONG
v1 after:
- outside2 seed 5 #46 (small, "wrong argument"): hidden writes `slice(p1,0,10)` as key, candidate writes `p1`. First differing input: p0 = "", p1 = "aaaaaaaaaaaaaaa" (15 chars); old writes key "aaaaaaaaaa", new writes the whole 15-char string. Needs a string longer than the literal 10.
- outside2 seed 7 #176 (big, result only): hidden `sat(sat(c2,c0), floor(c0))`, candidate `sat(c2, 10*floor(c0))`. First differing: p0="\ud800", p1=-1, p2="-", read answer "aaaaaaaaaaaaaaa", clock 1.5; old result "", new "a". Needs a long read answer together with a fractional clock.
Before (for reference): seed 5 #58 (-0), #106 (NaN clock + p1 true), #150 (clock -10 vs negated literal 10): fixed. Seed 7 #41 (NaN clock: `c0<=c0 or p1` vs `true`; input p0="b", p1=false, clock NaN): fixed. Seed 8 before: #139 (extra call, hidden slice(p0,c0,0)), #168 (missing call, result c1 clock): fixed by v2.
v2: none.
No scale1 or core1 WRONG remains in any edge run.

## Limits
- v1 numbers are the pass-line runs; v2 was written after seeing the seed 5 and 7 failures, so only seed 8 is fresh for it, and I ran seed 8 only once. v2 was not re-run on core1 or scale1 (it changes only the string set; core1 was already 0).
- Seed 5 known cases first run with budget 900 (right), final budget 500 (right again).
- The scale1 test is 40 programs, 6 built; one wrong program in 6 built. Built rate there is noisy (earlier re-run gave 7 vs 10). The edge run found the one wrong program fixed in 2 models, not more.
- Timeouts: "can't" is mostly "time" (20 s on a loaded PC), so built rates move by +-1 point between identical runs; the O seed 7 L3 miss is of that size but is reported as FAIL.
- core1 Q7 adds nothing over Q6 there (0 wrong both), so the claim "general fix" is shown on outside2 and scale1 only. Questions to the oracle are cheap here; with an expensive oracle the 1.7x matters more.
- Judges are tests, not proof. -0/NaN/control-char/length families fixed; other families (list shapes, unicode pairs, huge numbers) untested.

## Files and re-run (toyworld/edge1/)
PASS_LINES.md, edgegen.ts (the idea), build2.ts + run2.ts + run2.sh + summ2.ts (outside2 copy with `EDGE=1`, `EDGEV=2`, `EBUDGET`, `ONLYIDX`), fix3.ts + summarize_core.ts (core1_fix2 copy with Q7/Q8; its head-to-head line at the end of the summary crashes because F1 is not run, tables before it are fine), run_s.ts + summ_s.ts (scale1 copy, `EDGE=1`, `ONLYNAME`, adds judge3), jobs.txt / jobs2.txt (exact commands), results/.
Re-run (from edge1, NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules):
- outside2: `SMAX=6 CAP=300000 LIMIT=20000 EDGE=1 EBUDGET=500 [EDGEV=2] node run2.ts <tag> 0 1 60 <seed>` then `node summ2.ts <tag>`; before = same with `EDGE=0`.
- core1_fix2: `CAP=400000 SMAX=8 ONLY=Q6,Q7 node fix3.ts <tag> 0 1 60 <seed>` then `node summarize_core.ts <tag>` (about 31 min per seed).
- scale1: `MS=20000 BUDGET=1500 EDGE=1 MODEL=.../scale1/out/model_W2D3.json node run_s.ts test <tag> 0 1 40` then `node summ_s.ts <tag>`.
(The seed 5 known-case dev files K5b/K5e were deleted by accident before the final queue; their numbers are in the table above and are reproduced inside O5b/O5e.)
