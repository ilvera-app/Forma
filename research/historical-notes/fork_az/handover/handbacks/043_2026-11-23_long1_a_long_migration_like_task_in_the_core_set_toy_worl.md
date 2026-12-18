time: 2026-11-23T19:38:33.192Z
source: agent-ac8a9b71205ec0bf2.jsonl
(helper output, saved verbatim; not owner text)

# long1: a long migration-like task in the core-set toy world (2026-11-23)
(Written by a helper agent; saved by the main session. All code and results are in toyworld/long1/. No existing folder was changed; no processes of mine are left running.)

## Summary
1. Built a "repo" of N core-set functions that call each other (N = 10, 30, 100, 300; call depth 3 to 11), rebuilt every function from behaviour only, then applied a chain of 110 edits one after another.
2. Wrong functions after any step: 0. Seven normal runs (N = 10 x2, 30 x2, 100 x2, 300 x1) plus one deeper run (N=100, depth 11), 110 edits each. The cumulative-wrong curve is 0 from step 0 to step 110 in every run.
3. Built at the first rebuild: 90 to 100% per run (N=300: 295 of 300). All "can't" are small base functions (list or record shapes of size 5-6). Every function that calls another was built (0 "can't" among them).
4. The big finding: STALE COPIES. After an edit, 34% of the checked callers (92 of 272 at N=300) no longer matched the new behaviour. The builder had copied callee behaviour (example: `f129([x], "")` for the old `f129([x], " ")`) or built a constant. Without the per-step check on callers those would be wrong. The per-step check caught and repaired all of them in the same step.
5. Cheap check (only the functions whose behaviour can change) vs full recheck of the whole repo: 0 disagreements. Full recheck every step at N=10 and 30 (110 each), every 10 steps at N=100 and 300 (11 each); all 0 wrong.
6. Must-fail control: 5 planted subtle errors, 5/5 caught at their own step, in each of 3 runs (N=30, N=30 with other plant kinds, N=100). A weak check (200 random inputs only) caught some and missed some (one planted error was not flagged at its own step). Errors stayed in the repo up to 8 steps and spread to 2 callers.
7. Cost per step is flat along the chain (first third vs last third: 1007 -> 874 ms at N=300, 549 -> 280 at N=10) and the median is flat across N (225-383 ms at N=10, 384 ms at N=300). The MEAN at N=300 is 925 ms vs 395 / 535 at N=10: pass line L5 FAIL (see below).
8. Pass lines: L1 PASS, L2 PASS, L3 PASS, L4 FAIL (one run), L5 FAIL, L6 PASS, L7 n/a (no WRONG to show).
9. HONEST LIMITS: toy world, small functions (size 3-6), builder gets the call graph (who calls whom) as a hint, plus 2 decoys; "no hint" was not tested. Depth 10+ only in 2 runs (N=30 depth 10; deep run depth 11), the N=300 run has depth 9.
10. 0 wrong is a TESTED result (many fresh inputs, edge sets, edge questions, prover on 60-100% of functions), not a proof for all inputs.

## Design (what was built)
- Repo: function i has typed params (names f<i>_<k>) and a body in core language plus `call j(args)` nodes. Levels = min(12, N); callees mostly one level down (some two callees). A call "must matter" (replacing it by a zero value changes the output on at least 6 of 120 inputs); functions are not constant; inlined size at most 500; own size (call = 1 + args) at most 6.
- Reference behaviour of a function = the repo with calls inlined (call -> lets, unique param names, so no capture).
- READ + REBUILD: core1_fix2 / edge1 "Q7" builder (copy of the fix3.ts loop: edges at old constants, type-order flip questions, edge questions, disagreement questions) in a new enumerator (enum_lib.ts) where already rebuilt functions are extra pieces (`call`). Builder sees: names + types, answers of the old behaviour, constants of the old code (for choosing questions, as in Q1/Q4), and the HINT = callee names of the old code + 2 decoy functions. CAP = 150,000 candidates (core1_fix2 used 400,000).
- "Can't": the old code is kept for that function (legacy, not migrated). It never counts as wrong, and callers may still call it.
- Edit step: (1) new wish for f_k (kind A 40%: new body, same signature; kind M 60%: one literal / operator / branch changed); (2) rebuild f_k from behaviour; if "can't", the edit is REFUSED and rolled back (repo = old reference); (3) every transitive caller (union of reference calls and system calls) is validated against the new reference (own questions) and rebuilt if stale; (4) judge (separate code): 300 fresh random inputs + judgeEdges + judge3 + edge questions at the literals of both reference and system code + equivalence prover (equiv1) on the inlined pair; (5) full recheck on schedule.
- Cost = system CPU ms per step (rebuild + validation + repairs; judge cost reported separately), also candidates and questions.
- Control: after a step, a function in the affected set gets a subtle error (special case at one input value, `add(result,0)` that turns -0 into 0, or one operator/literal change), kept only if it is really wrong and wrong on under 2% of 2,000 random inputs. Strong mode: judge must flag it at that step, then the system rebuilds it. Weak mode: random-200 check only, never repaired, ground truth by the strong judge.

## Tables (final run, 110 edits per run; results/summary_final.txt)
| run | depth | built / N | can't | init wrong | edits applied | refused | wrong steps | cum wrong | full rechecks (wrong) | cheap missed |
|---|---|---|---|---|---|---|---|---|---|---|
| N=10 s11 | 5 | 10 | 0 | 0 | 110 | 0 | 0 | 0 | 110 (0) | 0 |
| N=10 s12 | 3 | 9 | 1 | 0 | 110 | 3 | 0 | 0 | 110 (0) | 0 |
| N=30 s11 | 10 | 29 | 1 | 0 | 108 | 2 | 0 | 0 | 108 (0) | 0 |
| N=30 s12 | 8 | 30 | 0 | 0 | 110 | 0 | 0 | 0 | 110 (0) | 0 |
| N=100 s11 | 8 | 98 | 2 | 0 | 110 | 4 | 0 | 0 | 11 (0) | 0 |
| N=100 s12 | 6 | 99 | 1 | 0 | 110 | 14 | 0 | 0 | 11 (0) | 0 |
| N=300 s11 | 9 | 295 | 5 | 0 | 110 | 6 | 0 | 0 | 11 (0) | 0 |
| N=100 s13 deep (DEEP=1, tag deep) | 11 | 100 | 0 | 0 | 110 | 6 | 0 | 0 | 11 (0) | 0 |

| run | mean callers checked/step | max | stale copies caught (of validations) | sys CPU ms/step mean | median ms | cands/step | questions/step | judge ms/step | init ms/function |
|---|---|---|---|---|---|---|---|---|---|
| N=10 s11 | 0.8 | 5 | 15 (91) | 395 | 225 | 28,805 | 2,216 | 105 | 1,378 |
| N=10 s12 | 0.6 | 3 | 28 (68) | 535 | 383 | 39,212 | 2,922 | 148 | 1,405 |
| N=30 s11 | 1.8 | 13 | 11 (189) | 548 | 304 | 34,745 | 3,311 | 734 | 982 |
| N=30 s12 | 2.1 | 16 | 64 (235) | 677 | 312 | 36,933 | 4,795 | 567 | 734 |
| N=100 s11 | 2.0 | 20 | 58 (218) | 550 | 344 | 34,587 | 4,633 | 261 | 754 |
| N=100 s12 | 1.7 | 16 | 58 (183) | 544 | 347 | 35,684 | 4,445 | 248 | 730 |
| N=300 s11 | 2.5 | 21 | 92 (272) | 925 | 384 | 54,458 | 4,931 | 699 | 756 |
| N=100 deep | 3.1 | 30 | 96 (343) | 765 | 329 | 46,879 | 6,116 | 283 | 579 |
No legacy fallback was needed in any edit step (0 callers failed to rebuild after a callee edit).
Per-step cost, first third -> last third of the chain (CPU ms): N=10: 549 -> 280, 600 -> 569; N=30: 568 -> 621, 743 -> 558; N=100: 585 -> 403, 543 -> 521; N=300: 1007 -> 874; deep: 743 -> 731.
N=300 mean is pulled up by 5 heavy steps (7.3 s, 7.1 s, 5.0 s, 3.9 s, 3.1 s; each rebuilt 2-9 callers); median step 500 ms, mean without the top 5 = 719 ms.
Built by inlined size at N=300: size <=10: 76/81, 11-30: 145/145, >30: 74/74. By depth: 0-2: 150/155, 3-5: 109/109, 6+: 36/36 (callers are easier: a call is a cheap piece).
Prover at the end (PROVEN-EQUAL / all): N=10 6/10 and 10/10; N=30 30/30 and 25/30; N=100 80/100 and 67/100; N=300 214/300 (71%); the rest UNKNOWN (tested only). Prover found 0 PROVEN-DIFFERENT where the judge found no difference (no conflict).

## Cumulative wrong vs step (function-steps wrong)
Steps 0, 10, 20, ... 110: 0 in every run (all 8 runs). Stale copies caught and repaired in the same step (cumulative, per 10 steps), N=300: 4, 5, 23, 40, 52, 60, 64, 68, 82, 84, 92; N=100 s11: 15, 22, 26, 34, 41, 42, 47, 52, 56, 57, 58; N=10 s11: 2, 4, 7, 7, 7, 9, 9, 10, 11, 11, 15. So the number of stale copies grows with the chain, and each one was removed at its own step; the "wrong" curve stays flat only because the check on callers exists.

## Every WRONG
None. No function was wrong after any step in any normal run, so there is no WRONG example. Examples of stale copies (caught, not wrong at step end), N=300 seed 11:
1. Step 1: f129 edited (kind M, now `lcat(f113(sat(f129_1,0)), f129_0)`). Caller f160, old code `lcat(f129([x], " "), [])`, built at start as `f129([x], "")` (equal then, different now). Rebuilt in the same step.
2. Step 2: f116 edited. Caller f248, old `not(f116(map(x, y => "-")))`, built at start as `lt(llen(f248_0), 1)` (a copy of the callee's old behaviour). Rebuilt.
3. Step 7: f200 edited. Caller f243 built as `lt(0, llen(x))`, no call at all. Rebuilt.
"Can't" at the first rebuild N=300 (all base functions, no calls): `lcat([x],["",x])`, `map(x, e => slice(e,-1,1))`, `map(x, e => lget(x,e,e))`, `[-1, mod(x,x)]`, `lcat([x],[x,x])`.

## Must-fail control (results/final_N30_s11_control, final_N100_s11_control, ctl2_N30_s11_control, and weak runs)
| run | planted at steps (planned 2,4,7,11,16) | kinds | caught at own step |
|---|---|---|---|
| N=30 strong | 5, 6, 7, 11, 17 | special case at one value (2.5) x5, random rate 1.25-1.7% | 5/5 |
| N=100 strong | 2, 4, 9, 11, 18 | 2.5 case x4, `add(result,0)` (-0 to 0) x1, random rate 0.3-1.7% | 5/5 |
| N=30 strong, run_c2.ts (tag ctl2) | 5, 6, 7, 13, 16 | special case at 0.5 x5 | 5/5 |
Planting was done at the first step at or after the planned one where a valid error existed, so some are 1-3 steps later than planned (still steps 2-18 of 40). After the planted function the judge flagged also 1 caller in 6 of 15 cases (error spread to a caller, caught at the same step). Example (N=100, `add(result,0)`): f2 input `[-0]` want `-0` got `0`. After repair: 0 wrong.
Weak check (random 200 only, no repair), N=30: truth (strong judge) wrong functions per step: 0,0,0,0,1,3,3,3,3,1,1,1,1,1,1,1,1,1,3,3,3,3,3,1,1,0,... The weak check flagged 5/5 planted at some step but only 4/5 at its own step (the 5th: flagged 0 at its own step, truth 3 wrong). Errors were carried silently up to 8 steps and spread from 1 to 3 wrong functions; they vanished only when a later edit happened to rebuild that function. ctl2 weak: same picture (up to 3 wrong, carried 7-8 steps).
Limit: all planted errors have random rate 0.3-1.7%; errors with rate 0 on random inputs (only found by literal-aware questions) were NOT verified as plants (stricter version produced none; see Limits).

## Pass lines (PASS_LINES.md, written before the final runs; never changed)
- L1 WRONG 0 after every step, N = 10, 30, 100, 300, 110 edits: PASS (0 in all 8 runs; 0 after initial rebuild).
- L2 full recheck 0 wrong, cheap check missed 0: PASS.
- L3 built >= 85% each N, N=300 within 5 points of N=10: PASS (90-100%; N=300 98.3% vs N=10 90 and 100%).
- L4 >= 100 edits applied, refused <= 10%: FAIL by one run. Applied 108-110 everywhere. Refused / (applied + refused): 0, 2.7, 1.8, 0, 3.5, 11.3 (N=100 s12: 14 of 124), 5.2, 5.2%. All other runs pass; N=100 seed 12 fails the 10% line. A refused edit never left a wrong repo.
- L5 mean per-step cost at N=300 <= 2 x N=10: FAIL. 925 ms vs 395 (same seed 11: ratio 2.34) and 535 (seed 12). Mean of both N=10 seeds = 465, ratio 1.99, but I do not call that a pass (N=300 has one seed, mean driven by 5 heavy steps). Medians are flat (384 ms vs 225-383) and the cost does not grow along the chain.
- L6 5/5 planted errors caught at own step: PASS (3 strong runs, 15/15).
- L7 numbers from scripts, every WRONG shown: no WRONG occurred; stale-copy examples above.

## Limits
- Toy: small functions (own size 3-6, inlined 3-500), add/if/string/list core language, no state, no outside world. The builder is the same bottom-up enumerator (limit size 8 with pieces).
- Hint: the builder is told which functions the old code calls (names only), plus 2 random decoys. Without the hint the library has up to N-1 pieces; NOT tested.
- Depth: realised call depth 3-11; depth 10 or more only in N=30 s11 and the deep run (N=100, depth 11). N=300 reached 9. Callers per function are few (mean 2-3 affected callers per edit, max 30), so a function with hundreds of callers was not tested.
- Only one seed at N=300; the L5 verdict has high noise (heavy tail steps).
- "Refused" and "can't" are counted honestly but my generator keeps functions small on purpose (edits A use own size <= 5, literals from the builder's own literal set 0,1,2,3,-1,10,0.5). Bigger or odd-constant edits would be refused more.
- Edit kinds: replace body or mutate one site. Not tested: signature changes, renames, moving code, edits that must NOT change callers (callers are meant to follow the edit; the judge compares to the reference after the edit).
- The judge uses edge sets that share ideas with the builder's questions (flip/literal/edge questions); prover covers only part (60-100% EQUAL, the rest UNKNOWN).
- Planted errors are all "special case" or one change with random rate over 0.3%; the planted-error test says the check catches those, not that it catches every subtle error.
- Plants were delayed 0-3 steps from planned (needed a valid candidate).
- Cost is CPU ms of one process while another process ran (2 processes on a 16-core machine).
- Initial N=10 s11 depth is only 5 (N=10 gives few levels and some functions call nothing).

## Files and re-run (toyworld/long1/)
PASS_LINES.md, repo.ts (generator, inlining, graph, edits), enum_lib.ts (enumerator copy with library pieces), builder.ts (Q7 loop with library), run.ts (driver, judge, control), run_c2.ts (control variant with other plant kinds), summ.js (tables), run_all.sh, show.js, t1.ts (dev test), results/*.jsonl (one line per step), results/summary_final.json, summary_final.txt, summary_deep.json, summary_ctl2.json, about 0.75 MB.
Re-run: `NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules OWNMAX=6 node toyworld/long1/run.ts <N> <seed> <edits> <normal|control|weak> <tag> [plantSteps]`; all final runs `sh toyworld/long1/run_all.sh` (about 25 min, 2 processes); the deep run: `DEEP=1 node run.ts 100 13 110 normal deep`; controls ctl2: `node run_c2.ts 30 11 40 control ctl2 2,4,7,11,16` (and `weak`); summary: `node summ.js final` (also `deep`, `ctl2`).
Dev runs (seeds 1 and 2, before the final run) were used to fix the generator and planted kinds; their result files were deleted. Final seeds 11, 12, 13 were not used in development.

