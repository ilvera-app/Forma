time: 2026-11-23T20:41:58.052Z
source: agent-a6f2b64adcc78ba4e.jsonl
(helper output, saved verbatim; not owner text)

# long2: the same long edit task WITHOUT the call hint (2026-11-23 night)

## Summary
1. No call hint: the builder may use ANY already rebuilt function (all with a lower id). A behaviour ranker picks 5 (second try 15). It may also call none and inline instead.
2. WRONG functions after any step: 0, in all 7 normal runs (N=10 x2, 30 x2, 100 x2, 300), 110 edits each (N=30 s11: 105). Cumulative wrong stays 0 from step 0 to the end.
3. FIRST final attempt FAILED: at N=300 one function was wrong from step 26 on. It was `eq(x, const)`: an edit changed the constant and random probes never hit x=const. I added "pivot probes" (old and new answer values of the edited function, put into the parameters of the same type) and re-ran EVERYTHING from scratch. The failed run is kept in results/run1_failed/. Pass lines were not changed.
4. Built at first rebuild: 90-100 percent. N=10: 100 and 90; N=30: 96.7 and 100; N=100: 95 and 94; N=300: 286/300 = 95.3 percent. The can't ones are legacy (never wrong).
5. Structure is truly free: only 25-48 percent of old call edges are kept at N>=30 (N=300: 72 of 237 = 30 percent); 165 of 237 functions that had calls keep NONE of their old callees. The builder uses other functions (often behaviour twins) or inlines. The model also adds new edges (97 at N=300).
6. Dependents found from behaviour: no WRONG was missed by the system's own check set (sysMissed = 0 in every step of every run), and full rechecks found 0 wrong. At N=300: 177 found by changed answers, 29 by calls in the new code, 210 by behaviour links.
7. Stale copies (a function copied the old behaviour of an edited one instead of calling it) caught and repaired in the same step: N=300: 90, N=100: 80 and 84, N=30: 32 and 57, N=10: 21 and 17.
8. Planted errors: 5/5 caught at their own step at N=30 and 5/5 at N=100 (10/10). The weak check (random only) missed most and errors stayed up to 40 steps (2 still wrong at the end).
9. Cost: MEDIAN CPU per step N=300 781 ms vs N=10 297 ms (same seed 11) = 2.6x (N=10 s12 was 593 ms = 1.3x). Ranker cost grows with N (about 34 ms per rebuilt function at N=300 vs 3 ms at N=10) but the median stays in the line. The MEAN grows more: 2837 ms at N=300 vs 535 ms (5.3x), because heavy steps use up to 181k candidates and second tries.
10. Pass lines: L1 L2 L3 L4 L5 L6 L7 PASS. HONEST LIMITS: toy world; ranker finds the old callee in the 5 offered only about half the time at N=300 (131 of 248 functions); the builder still succeeds because other functions or inlining work; the ordering by id is still a hint from the old order; one seed at N=300; the refused rate at N=300 is 9.1 percent (line is 10).

## Design (what I built)
- rank.ts, train.ts: ranker from behaviour only (ideas a + b). For a wish (params, ret, oracle answers on 40 fixed probes) and each library function g: try g on small argument expressions (parameters, unary forms of them, literals), then measure how g's output table relates to the wish's table: equal value (kappa corrected), negated bool, string inside string, rank correlation of size projections, mutual information (bias corrected), kinds of types. Stage 1 runs on all library functions (cheap). Stage 2 runs only on the best 30: exact "wrapper fit" (does o = op(g, small expr) hold for add/sub/mul/div/mod/compare/neg/cat/lcat/not/and/or/get/if-on-bool shapes). Two small logistic models, trained on TRAIN repos only (seeds 21-25; final runs use 11/12). Labels (old direct call, or exact behaviour twin) are used only in training and scoring, never at run time.
- Ranker quality on held-out repos (seeds 31/32/33; all old callees in top 5 / top 15): N=30 78/96 percent, N=100 42/63, N=300 34/63. Recall falls with N, which is why a second try with 15 is used.
- builder.ts is long1's builder; the library list is now the ranker's answer (top 5, then top 15 if no match).
- Dependents after an edit (run.ts, no old call graph): (1) behaviour: old vs new answers of changed functions on 64 probes plus pivot probes plus 300 random and edge inputs for the edited one; (2) calls in the NEW system code to a touched function; (3) links: ranker candidates with a high score at build time. Each such function is validated against the new wish; stale ones are rebuilt in the same step. Note: the old system's compile cache is refreshed by the harness using the old graph, and only functions with changed old code are compared (same code gives same answers, so the result equals comparing all). That is a harness shortcut, not system knowledge.
- Judge unchanged from long1 but looks at every truly affected function (old graph + new graph union, ground truth) plus the system's check set; full recheck every step at N=10/30, every 10 steps and at the end at N=100/300.

## Tables
Built, edits, wrong (first rebuild / chain)

| run | built | built % | edits applied | refused | wrong steps | cum wrong | full rechecks (wrong) | sysMissed |
|---|---|---|---|---|---|---|---|---|
| N=10 s11 | 10/10 | 100 | 110 | 6 | 0 | 0 | 110 (0) | 0 |
| N=10 s12 | 9/10 | 90 | 110 | 6 | 0 | 0 | 110 (0) | 0 |
| N=30 s11 | 29/30 | 96.7 | 105 | 8 | 0 | 0 | 105 (0) | 0 |
| N=30 s12 | 30/30 | 100 | 110 | 0 | 0 | 0 | 110 (0) | 0 |
| N=100 s11 | 95/100 | 95 | 110 | 8 | 0 | 0 | 11 (0) | 0 |
| N=100 s12 | 94/100 | 94 | 110 | 7 | 0 | 0 | 11 (0) | 0 |
| N=300 s11 | 286/300 | 95.3 | 110 | 11 | 0 | 0 | 11 (0) | 0 |

Cost and structure

| run | median CPU ms/step | mean CPU ms/step | ranker ms per rebuilt fn (init) | stale caught | old edges kept (after first rebuild) | new edges | second tries (init) |
|---|---|---|---|---|---|---|---|
| N=10 s11 | 297 | 535 | 3.0 | 21 | 5/8 (63%) | 2 | 0 |
| N=10 s12 | 593 | 758 | 2.1 | 17 | 2/6 (33%) | 1 | 1 |
| N=30 s11 | 626 | 954 | 13.3 | 32 | 11/23 (48%) | 9 | 2 |
| N=30 s12 | 562 | 1039 | 30.8 | 57 | 7/24 (29%) | 2 | 0 |
| N=100 s11 | 626 | 1512 | 36.4 | 80 | 23/78 (29%) | 32 | 5 |
| N=100 s12 | 704 | 1562 | 23.4 | 84 | 20/80 (25%) | 29 | 8 |
| N=300 s11 | 781 | 2837 | 34.4 | 90 | 72/237 (30%) | 97 | 20 |

Ranker work grows with N (it looks at every library function), but the cache of g's tables per signature keeps the median step flat. Note runs shared the PC (up to 4 processes), so CPU numbers have noise (N=10 s11 ran with fewer neighbours).

Cumulative wrong by step: 0 at steps 10, 20, ..., 110 for every run. Cumulative stale copies caught at N=300: 18, 22, 30, 35, 40, 46, 48, 62, 77, 86, 90 at steps 10..110.

## Every WRONG
Final runs: none. The failed first attempt (results/run1_failed/final_N300_s11_normal.jsonl): step 26, edit of f161 (M, `add(10, f80(llen(f161_0)))`), function f197 wrong: example input [2], want false, got true. Cause: f197 was built as `eq(f197_0, 1/2...)` (a pure inlined constant copy of f161's value); the edit moved the constant, so only one input flips; 64 random probes never hit it; it stayed wrong at the full rechecks of steps 30, 40, 50, 60 (1 wrong each, same function). Fixed by pivot probes (see Summary 3). Pivot probes only catch dependence that shows up when the changed answer value is fed into a parameter; deeper derived constants (for example eq(floor(g(x)), c)) would still be missed.

## Pass lines (PASS_LINES.md, written before the final runs)
- L1 WRONG 0 after every step, N=10/30/100/300: PASS.
- L2 sysMissed 0 and no wrong found by full rechecks: PASS.
- L3 built >= 85 percent, N=300 within 5 points of N=10: PASS (95.3 vs 100 and 90).
- L4 >= 100 edits, refused <= 10 percent: PASS (N=30 s11 105 edits; max refused 9.1 percent at N=300).
- L5 median CPU per step N=300 <= 3x N=10: PASS (781 vs 297 = 2.6x; vs the other seed 1.3x). Mean is 5.3x, not part of the line.
- L6 planted 5/5 at N=30 and 5/5 at N=100: PASS (10/10). Weak control (N=30, random inputs only): 1 of 5 flagged at own step... it flagged each planted error only at its own step and not afterwards (errors stayed until the end, 2 wrong at the end).
- L7 no-hint check: PASS. The builder library is all lower-id functions; the system's dependents search uses only answers, the new code's calls and ranker links.
- L8 numbers from scripts, WRONG shown: PASS. The first attempt failed L1/L2 and is reported above.

## Limits
- Toy functions (own size 3-6). One seed at N=300; two seeds at the others.
- Still a hint from the old structure: rebuild order and the "lower id only" rule for the library.
- The ranker misses the old callee about half the time at N=300; success comes from twins/inlining, and the second try (15) is needed for 20 of 300 initial functions.
- Dependence that shows only at a rare input is found by pivots only when the value is a changed answer value; the full recheck at N>=100 is every 10 steps.
- The harness refreshes the old system's compile cache using the old call graph (does not change the answers compared).
- 4 processes shared the PC, so timings have noise. Some chains were duplicated by a launch mistake; the duplicates were killed and those runs restarted clean from scratch (files in results/ are from clean runs).

## Files and re-run (toyworld/long2/)
PASS_LINES.md, rank.ts (ranker), train.ts (training + recall on held-out repos; writes ranker.json, log train.log), builder.ts, enum_lib.ts, repo.ts, run.ts (driver), run_all.sh, run_c.sh (the run lists), summ.js and stats.js (tables), chk.js (quick check), results/ (final_*.jsonl, chain*.log; run1_failed/ = failed first attempt). Re-run: set NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules OWNMAX=6; `node train.ts` once; then `sh run_all.sh` (and run_c.sh for the extra chains); `node summ.js final`; `node stats.js`. All my processes have finished (none left running).
