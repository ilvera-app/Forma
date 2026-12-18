# GC2: guess and check on bm1 T3 and T4 (2026-11-28)

## Short answer
- **T3 (same or not):** the hand heuristic (b) beats random (a). The learned input proposer (c) does **not** beat b. T3 is solved by guess-and-check without AI: b = 1.000 on test at 1000 calls.
- **T4 (find the bug input):** picking better *inputs* does not help at all (a, b, c all about 0.50). What helps is a learned guess of the **intended code**. The arm "c-twin" scores **0.864 +- 0.042 on test** (budget 200; b = 0.485). That is +0.38, paired SE 0.067, 5.6 SE. It needs about 14 node calls per item on average.
- Caveat on T4: the learned part is mostly a frozen pretrained code model (Qwen2.5-Coder-0.5B, next-token likelihood). These libraries are public, so the model may have seen and remembered the original code. Not tested.

## Built (all in gc2/, nothing edited outside)
- `ev.js`: node checker, 200 ms hard timeout per function call (vm timeout), args deep-copied per call. It uses the same output encoding as bm1 g_t3 / g_t4.
- `t3.py`: arms a / b / c. Each arm is a fixed sequence of 1000 inputs. We record the first input that shows a difference, so the score at budget K is just "a difference was found within the first K inputs". "Same" is claimed only when the budget is used up with no difference.
  - a = bm1's random generator.
  - b = code literals (also negative, +-1), 0, +-1, domain edges, then random mixes; lists: [], [v], [v,v], sorted, duplicates.
  - c = a ridge model per input "kind" (big, small, literal, literal+-1, equal args, tiny, edge; list kinds). It reads token features of the code, is trained on TRAIN only (how often each kind finds a difference), and is mixed 50/50 with b.
- `t4.py` + `twins.mjs` + `lm2.py`. During search only the shown function, the doc, the examples and the stated types are used. The private original is never run.
  - a / b / c (law check): claim "bug" if the shown function throws, returns NaN, or returns the wrong type.
  - twins: small edits of the SHOWN code, the reverse of common slips: operator swaps, +-1 on numbers, swapped ?: branches, dropped or added !, method swaps. 19-23 twins per item. A twin is kept only if it gives all 3 example outputs (this costs 3 calls, counted). Then inputs are tried until shown and twin differ.
  - btwin (no learning): claim "bug" if any twin differs from the shown code.
  - ctwin (learned): for each twin, delta = log-likelihood(twin) - log-likelihood(shown). This comes from frozen Qwen2.5-Coder-0.5B reading doc + examples + the function. Only twins with delta > tau are tried, highest first. tau is fit on TRAIN per budget (50: 0.0; 200 and 1000: 2.5). ctwin_b = the same with b inputs.
- The budget = node calls per item, all counted (law arms: 1 per input; twin arms: 3 per twin screen + 1 per tried input).

## Results (official bm1 `grade.py --grade`; +- = binomial SE; n: T3 dev 70 / test 128, T4 dev 34 / test 66)

T3
| arm | dev @50 | dev @200 | dev @1000 | test @50 | test @200 | test @1000 | test wrong-claimed "same" @50/200/1000 |
|---|---|---|---|---|---|---|---|
| a random | 0.971 +- 0.020 | 1.000 | 1.000 | 0.875 +- 0.029 | 0.922 +- 0.024 | 0.930 +- 0.023 | 16 / 10 / 9 |
| b hand (TRANSLATOR) | 0.986 +- 0.014 | 1.000 | 1.000 | 0.969 +- 0.015 | 0.984 +- 0.011 | 1.000 +- 0.000 | 4 / 2 / 0 |
| c learned + b (WITH-AI) | 1.000 | 1.000 | 1.000 | 0.938 +- 0.021 | 0.992 +- 0.008 | 0.992 +- 0.008 | 8 / 1 / 1 |

Paired on test: c - b = -0.031 +- 0.019 (@50), +0.008 +- 0.008 (@200), -0.008 +- 0.008 (@1000), so **no difference**. b - a = +0.094 +- 0.026 / +0.062 +- 0.021 / +0.070 +- 0.023. Wrong "different" claims: 0 in every arm.

T4
| arm | dev @50 | dev @200 | dev @1000 | test @50 | test @200 | test @1000 | test wrong no-bug / wrong bug @200 | test mean calls @200 |
|---|---|---|---|---|---|---|---|---|
| a random, law check | 0.529 | 0.529 | 0.529 | 0.500 +- 0.062 | 0.500 +- 0.062 | 0.500 +- 0.062 | 27 / 6 | 173 |
| b hand, law check (TRANSLATOR) | 0.500 | 0.471 | 0.441 | 0.500 +- 0.062 | 0.485 +- 0.062 | 0.485 +- 0.062 | 23 / 11 | 159 |
| c learned inputs, law check | 0.500 | 0.471 | 0.441 | 0.485 +- 0.062 | 0.485 +- 0.062 | 0.485 +- 0.062 | 24 / 10 | 160 |
| btwin, no learning (TRANSLATOR) | 0.412 | 0.353 | 0.353 | 0.500 +- 0.062 | 0.500 +- 0.062 | 0.470 +- 0.061 | 6 / 27 | 60 |
| **ctwin, learned (WITH-AI)** | 0.853 | 0.941 | 0.941 | **0.773 +- 0.052** | **0.864 +- 0.042** | **0.879 +- 0.040** | 6 / 3 | 14 |
| ctwin_b (learned choice, b inputs) | 0.824 | 0.912 | 0.941 | 0.758 +- 0.053 | 0.879 +- 0.040 | 0.894 +- 0.038 | 6 / 2 | 19 |

Paired on test: ctwin - b = +0.273 +- 0.082 (@50), +0.379 +- 0.067 (@200), +0.394 +- 0.068 (@1000). ctwin - btwin = +0.273 +- 0.073 / +0.364 +- 0.074 / +0.409 +- 0.075. c - b (inputs only) = -0.015 +- 0.015 / 0 / 0.

Score vs budget:
- T3: c does not save calls. At 50 calls c is a little worse than b (not significant). At 200 and 1000 they tie.
- T4: ctwin reaches 0.86 using only 14 calls on average. b uses 160-780 calls and stays at 0.49.

## Pass lines (PASS_LINES.md, written before any dev/test number)
- L1 a@200 reproduces bm1 random testing 0.922: **PASS** (0.922 exactly).
- L2 c beats b by more than 2 SE on test:
  - T3: **FAIL**.
  - T4 input proposer c: **FAIL** (0.000).
  - T4 c-twin (the learned arm, declared in PASS_LINES): **PASS** (+0.38, 5.6 SE at 200; also more than 2 SE at 50 and 1000).
- L3 budget: T3 no saving. T4 c-twin uses about 14 calls versus 160 for b and scores much higher.
- L4 wrong-claimed counted (tables). T3 wrong "different" = 0: **PASS**.
- L5 frozen before test, test run once: **PASS**.
  - T3: nothing tuned on dev (dev has no traps, so every arm is about 1.0).
  - One fix after the dev numbers: the "literal" kind in c used the wrong value list (a code bug found by reading).
  - T4: tau fit on TRAIN only. Window sizes were changed for speed before any T4 number.
- L6 looked at cases: **PASS** (below). L7, L8: **PASS** (2 threads, Idle, at most 2 processes, no GPU or network, no leftover processes).

## Cases looked at (test)
- T3 right (c@200):
  - two `trap` pairs called "same" correctly;
  - two `sat` pairs called "same" correctly;
  - `piecewise` counterexample [-384,-445,-942];
  - `reverse-sort` counterexample [[]] (-Infinity vs Infinity).
- T3 wrong (the only one at c@200): T3/119 `trap`. A writes the constant as (36+1) and B writes 37. The difference needs n=37 together with k < -37. b finds it within 1000 calls.
- T4 right bug items (ctwin@200):
  - ip-address `10 -> 9`: twin "9 -> 10", delta 10.2, input " 10";
  - radix3 `+ -> -`: twin "- -> +", delta 15.2;
  - spacetime titleCase `1 -> 2`: twin "2 -> 1", delta 8.9, input "/GMT";
  - ms fmtLong `>= -> <`: twin "< -> >=", delta 17.6, input 1000;
  - ufo withBase `|| -> &&`: twin "&& -> ||", delta 10.3.
- T4 right ok items: polished division, radix3 lazyCatchAll, radashi capitalize, etc. (all twins had a negative delta).
- T4 wrong (9):
  - 5 bugs where the right twin had a small delta (0.8-1.6) or did not exist: colorToInt round->floor, ms parse toUpperCase, spanAll + -> -, dotSegments swap ?:;
  - isAlphaNumeric f1: the right twin was above tau, but no differing input was found within 200 calls;
  - dotSegments f1: picked a wrong `||` site, so the input does not break the intent;
  - 2 false alarms: radix3 appendsCleanly and fflate dbf.
- The grader agrees with the eye on every case looked at.

## Limits (plain)
- T3 needs no AI. Every trap constant is written in the code text, so the hand heuristic finds it.
- The T4 win comes from a frozen pretrained code model's language-model head. The bm1 TRAIN part learned only one threshold per budget. MODEL.md section 26 says to drop the donor's language-model head; this arm uses it. The owner should decide if it counts.
- Possible memory: Qwen2.5-Coder was trained on public GitHub, and these repos are public. A high delta for the original may be recall, not understanding. Not tested; a fair test needs code the model cannot have seen.
- The twin list holds the original for 31 of the 33 bug items in test (94%). Bugs outside the slip list cannot be found this way. bm1 T4 uses planted single-edit bugs only, which suits this method; real bugs will be harder.
- T4 "bug" claims are guesses about intent; 3 of 66 were wrong bug claims.
- CPU: the code model takes about 15 s per item on 2 threads (once per item, not per node call).

Files: PASS_LINES.md, ev.js, t3.py, t4.py, twins.mjs, lm2.py (lm.py = slow first version, unused), look.py, out/ (hits, runs, answers, score json), logs/.
