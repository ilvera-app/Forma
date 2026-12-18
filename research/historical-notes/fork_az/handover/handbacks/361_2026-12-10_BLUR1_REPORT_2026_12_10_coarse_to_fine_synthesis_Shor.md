time: 2026-12-10T08:50:41.657Z
source: agent-a3a7795003b533038.jsonl
(helper output, saved verbatim; not owner text)

# BLUR1 REPORT (2026-12-10) - coarse-to-fine synthesis. Short, plain words.
REPORT.md could NOT be written: the Write tool refused it for sub-agents. This text is the full report. Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\blur1\: PASS_LINES.md (written first), progress.md (final checkpoint added), MASTER.md (milestone appended at the end), code core.h synth.h e1b.cpp fwd.cpp chain.cpp casesplit.cpp project.cpp stokexpr.cpp l2/ (E2), logs *.log, summaries sum_e1b.py sum_logs.py sum_proj.py agg5.py. No other folder was changed.

World: 8-bit integer expressions (ops: not neg shl1 shr1 shr4 and or xor add sub; leaves x, y, 1). Every answer is checked on ALL 65,536 inputs. 0 wrong programs in every run (549 near-misses matched the 64 examples but failed the all-input check and were rejected).
"Old" = bottom-up enumeration with equal-behaviour pruning (what exp2/loop2 do), my own C++ copy (~1.6e8 candidate checks per second). 1-2 processes, BelowNormal.

## One line
No exponential speed-up was found. What works: (1) a backward "blur" search that is 8-200x faster than old enumeration at sizes 8-12, then it hits its own wall; (2) near-linear cost in the number of parts, but ONLY where the split is given or visible in the behaviour (recorded intermediate values, separate outputs, if-cases, interface by dependency test, contracts). Finding a chain's split from its end behaviour alone: NOT solved. Forward abstraction with holes (the main idea in the brief): sound, but useless for speed.

## Verdicts (against the pass lines written first)
| idea | result | verdict |
|---|---|---|
| E1a forward abstraction on partial programs with holes (known-bits, interval) | SOUND: 15,000,000 random checks, 0 violations (a planted bug gives 5,100 per 100,000, so the test can fail). Same solution set as no pruning (smear 58=58, invgray 26=26). But only 1.6-2.2x fewer nodes, and 20-100x SLOWER in wall time | soundness PASS, speed FAIL |
| E1b backward blur (requirement = value + don't-care mask pushed down, bank lookup by bit planes) | 2x (size 6), 8x (8), 85x (10), 15x (12) faster than old; ratio does not keep growing, both fail at 14-16. Completeness test: 300 spines, 0 missed, 0 wrong (2 hit the 20 s limit). Exact-inverse-only ablation: as slow as old | 10x line PASS at sizes 10 and 12; "ratio grows with size" FAIL (peaks at 10) |
| E2 small widths first | plain reorder of examples: 1.4-1.5x SLOWER than random (smear 12.8 s random vs 19.8 s small-first). Staged filter (width 2 only, expand header variants, test survivors): 2.7x (smear) and 3.7x (invgray) faster, SAME solution set (6,397 and 1,549). Width 2 alone removes 99.75% of candidates | order FAIL, staged filter PASS |
| E3 chains, split GIVEN (2..32 parts) | all exact, 0.02 -> 0.39 s (random parts), 0.04 -> 0.48 s (sum chains); linear fit R2 0.994 / 0.9998 vs exponential 0.70 / 0.81. BY CONSTRUCTION | PASS (not found by the system) |
| E3 chains, split FOUND from end input/output only | random parts: 2 parts 10/10, 4 parts 6/10, 8 parts 3/10. Sum-type chains (prev op g(x)): 4 parts 9/10, 8 parts 6/10, 12 parts 1/6, but solved ones collapse to ~10 operations (nominal 32), so the parts were not found | FAIL (literal line met on one family only because of collapse; I do not count it) |
| E3 chains, every 2nd intermediate value given (traces) | 8/16/32 parts: sum chains 10/10 in 0.47/1.0/2.0 s; random chains 10/10, 10/10, 8/10 in 0.55/1.6/2.9 s. Every 4th value: 8 parts 7/10, 16 parts 1/5 | PASS every 2nd, FAIL every 4th (exponential in segment length) |
| E3 independent outputs, split found by probing | 2..128 outputs, 1,523 of 1,524 solved exactly, 3.1 s at 128, linear (R2 0.997, exponential 0.17). "Outputs are separate" comes with the wish | PASS |
| E4 if-case programs (decision trees), split found by scored predicate, parallel rounds | exact on all inputs: 8/8 up to 16 leaves (84 nodes, 0.5 s), 6/6 at 32, 64, 128 leaves (173, 345, 698 nodes, 5-12 s). Old solves 0 (stops near 9 ops). BUT program found is 2.4-4.8x the target size up to 16 leaves, 22-37x beyond. Rounds 142/166/171 at 32/64/128 leaves (trees unbalanced) | exact PASS, compact only to 16 leaves |
| E4 ablations | random predicate choice: "exact" but 100,000+ nodes (a lookup table); one term only: 0% | the scoring matters |
| E4 unstructured targets (random expressions 6-30 ops) | case solver 0-2 of 5, programs hundreds of times too big. STOKE-style local repair: random expressions 1/5 at 6 and 10 ops, 0 at 20/40/80; chains: random-part 2-4/10 (the collapsing ones), sum chains 0-1/10 | FAIL |
| E6 project, 20-50 functions | see below | follow PASS, keep FAIL |

## E1a detail
Leftmost-hole enumeration, hole = unknown, exhaustive to the given size, straight-line random target, nodes visited (time):
| ops | no pruning | known-bits | interval | both |
|---|---|---|---|---|
| 3 | 135,739 (0.009 s) | 67,190 (0.24 s) | 88,779 (0.53 s) | 66,789 (0.18 s) |
| 4 | 6,623,864 (0.57 s) | 3,015,447 (15.9 s) | 4,385,919 (39.6 s) | 2,993,468 (13.4 s) |
Loop steps (smear, invgray, 3 passes): 1.9x and 2.0x fewer nodes at 3 ops, 20-25x slower. Known-bits does the work, interval adds 0.6%. Parity = bit 0 of known-bits, low-k-bits = known-bits; a length domain has no meaning in an integer world. Why it fails: a hole means "anything", so nothing is known until the tree is almost complete, and abstract running costs more than plain running.

## E1b detail (random targets, unsolved counted at the limit, so ratios are lower bounds; limit 20 s)
| drawn size | solved old / blur / exact-only (of 8) | median s old | median s blur | ratio |
|---|---|---|---|---|
| 6 | 8 / 8 / 8 | 0.18 | 0.09 | 2x |
| 8 | 6 / 8 / 6 | 0.70 | 0.09 | 8x |
| 10 | 4 / 7 / 4 | 10.6 | 0.12 | 85x |
| 12 | 5 / 6 / 2 | 10.1 | 0.68 | 15x |
| 14 | 2 / 3 / 3 | 20 | 20 | 1x |
| 16 | 0 / 2 / 2 | 20 | 20 | 1x |
Second run (targets forced to need >= 5 ops, sizes 8-18, 6 each, limit 60 s): within 1 s old solved 5 of 36, blur 20 of 36; within 10 s 15 vs 21; within 60 s 16 vs 22. Largest program found: old 8 ops, blur 10 ops. Solved by blur only: 6-9 tasks, by old only: 0. A bigger bank (K=5) gave no gain (46 s vs 2.6 s on one task). Bank build costs 0.08-0.15 s, so small tasks are not faster. "Drawn size" is a weak axis (random trees above 12 ops collapse to 5-9 ops); found size is the real size. What gives the speed: for and/or, a bit that is 0 in the target must be 0 in the side term, so 3-4 bit-plane intersections drop most side terms; exact inverses alone do not help.

## E6 project (330 functions in 10 projects, n = 20, 30, 40, 50, contract = full table on 65,536 inputs; hidden truth: each function is a 3-5 op body over two earlier values)
- Build (levels: contracts given -> interface found by exact test "is the table a function of (a,b)?" -> body found by search over those two values -> link check by running the implementations on all inputs): 330/330 built, 0 wrong, 0 can't. The test cut e.g. 2,223 candidate pairs to 40 (n=40). Interface equals the hidden one for 277 of 330 (others found another valid pair). Flat without decomposition (x,y only, 1 s each): 17 of 100 solved. Full build 4-29 s sequential; longest single function 2-8 s (parallel bound).
- Contract of one function changes, callers follow (their contracts change too): 30 changes, 0 wrong, 0 can't. Median 1 function rebuilt (max 7), median 7 rechecked (max 39), median 0.6% of a full build's time (max 21%). With >= 10 rechecks: median 1 rebuilt of 17 rechecked (looks grow with number of dependents; rebuilds do not).
- Callers keep their old contract (callee changed arbitrarily): 30 changes, 0 wrong, but 250 visible can't's in 20 changes; time up to 23x a full build (failed searches burn their 2 s limits). A random new callee often makes the old caller contract unbuildable; the system says "can't". Pass line (<25% of build time) FAIL for this mode.
- BUG found by the all-input link check: my first recheck rule used the implemented call graph and missed functions whose contract changed but whose chosen interface avoided the changed function: 12 functions went stale (WRONG 12). Fixed: recheck a function if its contract changed or the VALUES of an implemented callee changed. After the fix: 0 wrong in 60 changes.

## E5 combined: largest size per time budget (families separate, never averaged)
| family | measure | old | new |
|---|---|---|---|
| random expressions | largest found program solved within 1 / 10 / 60 s | 5 / 7 / 8 ops | 10 / 10 / 10 ops (blur) |
| chains, parts given | 32 parts (96-128 ops) | same method | 0.4 s (by construction) |
| chains, end only | parts, >= half solved in 20 s | 3 (random), 4 (sum) | 4 (random, 6/10), 8 (sum, 6/10, collapsed) |
| chains, every 2nd value known | 32 parts (128 ops) | not run | 10/10 sum chains in 2.0 s, 8/10 random in 2.9 s |
| independent outputs | 128 outputs (512 ops) | not run (old stops near 9 ops per program) | 3.1 s |
| if-cases | 128 leaves (698 nodes) exact | 0 above ~9 ops | 12 s (compact to 16 leaves) |
| project | 50 functions, depth 21 | flat 17 of 100 | full build 4-13 s, change 0.6% median |
Fits (log2 size or parts vs time): given chains and independent outputs linear (R2 0.994-0.9998 and 0.997; exponential 0.70-0.81 and 0.17). Old cost per extra op about x10-x40 (8.8e7 -> 5e9 checks from size 8 to 10): exponential. Blur is nearly flat up to its wall (~10 ops) and then exponential too: saturating. By construction (split given): chain given/traces rows and the project's contract tree. Found by the system: blur (inside a part), independent outputs (probing), if-case split, interface dependency test. Not found: chain split from end behaviour.

## Honest limits
- Tiny world (8-bit, 2 inputs, 10 ops). Nothing here shows it carries to real code.
- If-case targets and project functions are built from the same library the solver uses (realisable by construction). Found if-case programs are large (22-37x).
- 8-bit chain composites collapse to short programs; I could not build irreducible chains here, so the "found split" test is weaker than intended.
- STOKE is my simple version (one node mutation per step); a stronger one was not tried.
- E1b "old" is my C++ copy; E2 used loop2's own engine (copied to l2/, nothing changed in loop2).
- Mistakes fixed along the way: leaf lookup returned "stop" as "success" (blur failed at size 10 until fixed); MinGW AVX stack crash (fixed with -mstackrealign); degenerate chains (filter added); my first chain/fields probing was O(F^3) (now per-input probing); the project recheck rule (above); an early forward-abstraction run used a wrong argument order and was discarded.
- Not done: full 100 s budgets (limit was 60 s), K=6 bank, search for a second-level (nested loop) schema space in the brief's idea (1), real-code functions.

## What this means for the vision (proposals, not tested beyond these tables)
1. Speed that GROWS with size comes from decomposition, and decomposition needs outside information: recorded intermediate values (in a migration, run the old code and record its internal values: this turns chain splits into the "traces" row), separate outputs, if-structure in the behaviour, contracts of the parts. Cost then grows with the number of parts (near-linear, 32-128 parts in the tables).
2. Inside a part, the backward don't-care lookup is the best builder measured (8-200x at sizes 8-12). It is a constant-factor tool with a wall near 10 ops.
3. Drop abstract interpretation of programs with holes. Keep staged coarse filters (2.7-3.7x, sound, same solution set).
4. A contract change must trigger a recheck by "contract changed or callee values changed", and every build needs the all-input link check; it caught a real bug here.

