# GC3: does the c-twin gain come from memory? (2026-11-28)

## Short answer
- **The gain survives on fresh code.** On 80 new functions written today, c-twin scores **0.912 +- 0.032**; no-learning btwin scores 0.575 +- 0.055. Paired gap +0.338 +- 0.061 (5.5 SE).
- **The gain survives renaming.** On the 66 bm1 test items with every name changed and the docs reworded, c-twin scores **0.818 +- 0.048**; btwin scores 0.530. Paired gap +0.288 +- 0.077 (3.7 SE).
- **Renaming costs a little, and the drop is too small to call.** c-twin goes from 0.864 to 0.818 on the same 66 items: paired drop 0.045 +- 0.050, which counts as "no difference". The few items that got worse lost real information, such as a function called `division` that is now called `f`.
- The model remembering public code does **not** explain the GC2 result.

## Table (budget 200 node calls per item; frozen gc2 settings, tau = 2.5; +- = binomial SE)
| set | n | btwin (no learning) | ctwin (frozen Qwen) | ctwin - btwin (paired) | ctwin wrong no-bug / wrong bug | ctwin mean calls |
|---|---|---|---|---|---|---|
| ORIG bm1 T4 test | 66 | 0.500 +- 0.062 | **0.864 +- 0.042** | +0.364 +- 0.074 (4.9 SE) | 6 / 3 | 14 |
| RENAMED bm1 T4 test | 66 | 0.530 +- 0.061 | **0.818 +- 0.048** | +0.288 +- 0.077 (3.7 SE) | 5 / 7 | 16 |
| FRESH (new code) | 80 | 0.575 +- 0.055 | **0.912 +- 0.032** | +0.338 +- 0.061 (5.5 SE) | 7 / 0 | 9 |

Other budgets (ctwin - btwin, paired): ORIG +0.273 / +0.409 at 50 / 1000; RENAMED +0.258 / +0.318; FRESH +0.312 / +0.325. All are above 3.7 SE.

Memory checks:
- ctwin ORIG - RENAMED, paired on the same 66 items: +0.030 +- 0.053 (@50), +0.045 +- 0.050 (@200), +0.076 +- 0.054 (@1000). All under 2 SE, so "no difference".
- ctwin ORIG - FRESH: -0.049 +- 0.053 (unpaired). FRESH is not lower.
- Score the model gives the right fix (delta of the twin that equals the original), bug items:
  - ORIG: median 8.9, 27 of 31 above tau;
  - RENAMED: median 7.7, 25 of 31 above tau;
  - FRESH: median 6.5, 34 of 40 above tau.
  So the model's preference for the right fix gets a bit weaker without the real names and text. It stays strong.
- Twin coverage (the right fix is among the twins that pass the 3 examples): ORIG 31/33, RENAMED 31/33 (same twin lists, same example screens), FRESH 40/40.
  `summary.py` prints 23/33 for RENAMED. That number is a text-compare artifact: its ref_js was renamed from JS, not transpiled again. I checked the twin lists and screens directly: they are identical to ORIG.
- Input-only arms b and c stay at about 0.49 on every set, as in GC2.

## Pass lines (PASS_LINES.md, written before any GC3 number)
- L0 reproduce: **PASS**. The gc3 copy gives ORIG ctwin 0.864 and btwin 0.500, exactly the gc2 numbers. The twins, the input runs and the model deltas are identical to gc2's files (max difference 0).
- L1 fresh main: **PASS** (+0.338, 5.5 SE).
- L2 renamed main: **PASS** (+0.288, 3.7 SE).
- L3 memory: drop ORIG -> RENAMED = 0.045 +- 0.050, under 2 SE, so the result does not depend on remembered names/text. FRESH is not lower than ORIG.
- L4 set checks: **PASS**.
  - FRESH: 40 bug / 40 ok. Every example matches the shown and the original code. For every bug item, the copied grader confirms the first known input breaks the intent.
  - RENAMED: old and new shown code, and old and new original code, give the same output on examples + known inputs + 300 inputs, for all 66 items.
- L5 looked at cases: **PASS** (below).
- L6 SEs given: **PASS**.
- L7 rules: **PASS**.
  - 2 threads, Idle node children; no GPU, no network; nothing edited outside gc3/; no leftover processes.
  - Process limit: once, early on, the fresh-set build overlapped the ORIG input run for a few minutes (up to 4 project processes). After that everything ran in sequence.

## Cases looked at (ctwin @200)
Right (FRESH, bug):
- triangleKind, planted `|| -> &&`: twin `&& -> ||`, delta 9.1, input [100, 2, 3] (2 sides too short, but the buggy code still says "scalene").
- kebabFromCamel, planted `>= -> >`: twin `> -> >=`, delta 7.1, input "--X10X".
- toRoman, planted `floor -> ceil`: twin back, delta 5.7, input 45.87.
- clampPercent, planted `0 -> 1`: twin `1 -> 0`, delta 6.6, input 0.5.
- editDistance, planted `1 -> 2`: twin back, delta 9.9, input ("same", "sa").
- All 40 FRESH clean items: no twin above tau, so no false alarms.

Wrong (FRESH: all 7 are missed bugs, no false alarms):
- bmiCategory `<= -> <`, truncateText `<= -> <`, nthWord `>= -> >`: the right twin has a small delta (0.7-1.5). Boundary slips look natural both ways.
- rotateLeftText `trunc -> round`, distanceLabel `round -> floor`, weightedAverage `min -> max`: the right twin is just under tau (-0.8 to 2.3).
- choose `- -> +`: the right twin has delta 12.4, but no input in 200 calls showed a difference.

Wrong (RENAMED, 12):
- 7 missed bugs, mostly the same ones GC2 missed: colorToInt, spanAll, isAlphaNumeric, addition, pairIndex, plus 2 cases where the chosen input does not break the intent.
- 5 false alarms. One is new and clearly caused by renaming: the polished `division` helper is now `f(a, b) { return a / b }` with no doc. The model then likes `/ -> *` (delta 3.7). Without the name, nothing says it should divide. The others are isXmlEscapable `128 -> 127`, exactKey, formatNum and appendsCleanly (that one was a false alarm in GC2 too).
- The grader agrees with the eye on every case looked at.

## How the sets were made
- FRESH (`fresh/funcs_a.ts`, `fresh/funcs_b.ts`, `fresh/build_fresh.py`, `fresh/gen_fresh.mjs`):
  - 81 TS utility functions (parsing, formatting, math, string, list helpers), 5-30 lines, each with a doc comment and 3 hand examples. Written today for this test, before any arm ran; not changed after.
  - Inputs are recorded on the original code: the 3 hand examples + 37 generated edge or random values.
  - Mutants use bm1's exact site list, shuffle seed and acceptance rule (1 to 90% of rows differ, at most 30% throw). One change from bm1: all accepted mutants are kept (bm1 stopped at 4). For a bug item, I picked at random among the mutants that leave all 3 hand examples unchanged, so the shown examples are the hand examples for every item, bug or clean.
  - 40 bug items + 40 clean items (1 unused function).
- RENAMED (`renamed/rename.mjs`, `renamed/docs_reworded.py`, `renamed/build_renamed.py`):
  - TypeScript-API renaming of every declared name (target -> `f`, top-level helpers/consts -> `h1..`, other names -> `v1..`).
  - Code comments removed; the 46 docs reworded by hand without project or identifier names.
  - String literals and logic are unchanged.
- Arms: the gc2 code copied unchanged (`t4.py`, `twins.mjs`, `lm2.py`, `ev.js`, `common3.py`), with the gc2 c-model and tau. The grader is a copy of the bm1 T4 logic (`g_t4.py`, `grade4.py`).

## Limits (plain)
- FRESH code is new text, but simple utility functions are like code the model has seen many times. The test rules out recall of these exact functions. It does not rule out the model knowing common idioms; that is the skill we want it to use.
- FRESH is a bit easier than bm1: shorter code (median 8 lines vs 11), clean "textbook" style, and more `0 -> 1` bugs (11 of 40). btwin is also higher there (0.575 vs 0.50).
- RENAMED keeps string literals (e.g. "__rou3_esc_"), so it removes names and comments, not every trace of the source.
- The bugs are still single planted edits from a fixed list. Real bugs will be harder (same limit as GC2).

Files (gc3/): PASS_LINES.md, REPORT.md, tasks/{orig,renamed,fresh}.jsonl, out/t4_score_{set}.json, out/summary.txt, out/look_{set}.txt (per-item cases), check_sets.py, summary.py, logs/.
