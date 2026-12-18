time: 2026-11-28T00:35:28.431Z
source: agent-adc6af08775bce8c7.jsonl
(helper output, saved verbatim; not owner text)

## RC1 REPORT: recursive reasoning core, bm1 T2 (examples -> program)

## Summary
1. I built RC1: a small recursive core (one 2-layer block used again and again) over a graph of 6 example-row nodes and 32 program-token slots. It has latent z and answer y, deep supervision at every step, and a halt head. The exact checker runs after every step and its verdict goes back in as input.
2. It follows the Tiny Recursive Model recipe, scaled down. TRM uses latent z and answer y, n=6 z-updates then one y-update, T=3 cycles (only the last with gradient), up to 16 supervision steps with detached carry, a halt head, and EMA weights. I used 1 z-update per step, 4 steps, no EMA, and a simple halt head.
3. **Result: it does NOT work at this scale. Every model solves 0 to 2 of 184 test items (0 to 1.1%).** No model differs from another by more than 1 SE.
4. **All PASS_LINES fail:**
   - P1 (RC beats NR-small): fail, difference 0.000.
   - P2 (RC beats NR-deep): fail.
   - P3 (solved rate rises with steps): fail.
   - P4 (feedback helps): fail, difference 0.000.
   - P5 (WRONG = 0): **fail.** 2 to 4 of 184 claimed answers fit the 6 shown rows but are graded wrong.
5. I cannot say whether recursion or checker feedback helps. The models are too weak: after 1,600 training steps the training "fits 6 shown rows" rate is about 10%, and exact token match is about 1%.
6. For context, dx1 sketch-and-fill scores 0.810 and tl1 think loop 0.832 on the same test (recorded runs). They use a big exact search, so they are not an equal-compute baseline. The pure-net route is far behind them.
7. I found and fixed a bug midway: binder tokens (map/fold/filter variables) were encoded off by one. Round 1 used the buggy encoding. Round 2 (the reported numbers) is after the fix and was checked: the true program round-tripped through tokens and the real evaluator fits the shown rows on 184/184 test, 87/87 dev, 600/600 real and 1500/1500 synthetic items.
8. Not run: T3 (random testing already scores 1.0 on dev, so no room to measure), and T1, T4, T5 (other graders / Lean, out of budget).

## Setup (what was measured)
- **Task and grading:** bm1 T2 test, n=184, held out by source. The bm1 grader (`g_t2`) decides every solved / wrong. The model sees only the 6 shown rows. Claim rule: the first step whose program fits all 6 shown rows. No fit means no claim.
- **Training data:**
  - 24,000 synthetic typed programs, with outputs computed by the real evaluator.
  - 1,622 real programs from dx1/data (the test source and the dev source were excluded).
  - Any program whose token sequence equals a dev or test truth was dropped.
  - The model never saw bm1 test or dev rows.
- **Equal budget:** every model got the same 1,600 steps, batch 32, lr 1e-3.
- **RC checker feedback:** per row, what the current program outputs, the wrong flag, an error flag, and type/length match.
- **Denoising start:** half of the RC batches start y from corrupted truth, so the loop learns to refine. This is my addition; TRM does not do it.
- **Variants (311,046 params each unless noted):**
  - RC: recursive, 4 steps, checker feedback.
  - RC-nofb: same net, feedback zeroed.
  - NR-small: one pass, same 2-layer block, equal params.
  - NR-deep: one pass, 16 layers, 1.60M params, equal compute to RC at 4 steps.
- **Candidates per budget:** NR variants get K checked candidates (the argmax plus K-1 samples), the same number of checker calls as RC steps.

## Table 1: solved rate on test (n=184, grader decides; +- binomial SE)
| model | params | budget 1 | 2 | 4 | 8 | claimed-wrong @4 / @8 |
|---|---|---|---|---|---|---|
| RC (recursive + checker feedback) | 311,046 | 0.000 | 0.005 +- 0.005 | 0.005 +- 0.005 | 0.005 +- 0.005 | 2 / 2 |
| RC-nofb | 311,046 | 0.005 | 0.005 | 0.005 | 0.005 | 3 / 3 |
| NR-small (equal params) | 311,046 | 0.005 | 0.005 | 0.005 | 0.011 +- 0.008 | 4 / 4 |
| NR-deep (equal compute) | 1,603,974 | 0.000 | 0.000 | 0.000 | 0.011 +- 0.008 | 4 / 4 |

## Table 2: recursion curve (solved rate vs step)
Steps 5 to 8 for RC and RC-nofb go past the 4 steps they were trained on.

| model | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| RC | 0.000 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 |
| RC-nofb | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 |
| NR-small | 0.005 | 0.005 | 0.005 | 0.005 | 0.005 | 0.011 | 0.011 | 0.011 |
| NR-deep | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.005 | 0.011 | 0.011 |

In counts out of 184: RC solves 1, RC-nofb 1, NR-small 1 to 2, NR-deep 0 to 2. RC rises from 0 to 1 between step 1 and step 2, which is one item and z=1.0, not a real rise.

## Table 3: by difficulty at budget 4
Only the easy label has any solves: 1 of 50 for RC, RC-nofb and NR-small, and 0 for NR-deep. Medium (n=64) and hard (n=70) are 0 for all four models.

## Paired differences at budget 4 (mean diff +- paired SE)
| comparison | all items |
|---|---|
| RC - NR-small (P1) | +0.000 +- 0.008 |
| RC - NR-deep (P2) | +0.005 +- 0.005 |
| RC - RC-nofb (P4) | +0.000 +- 0.000 |
| RC@4 - RC@1 (P3) | +0.005 +- 0.005 |
| RC@8 - RC@4 | +0.000 +- 0.000 |

All are "no difference" (every |z| is 1 or less).

## Pass lines (PASS_LINES.md was written before the test runs)
| line | verdict |
|---|---|
| P1 RC beats NR-small by more than 2 SE | FAIL |
| P2 RC beats NR-deep by more than 2 SE | FAIL |
| P3 solved rate rises with steps | FAIL |
| P4 feedback helps | FAIL |
| P5 WRONG = 0 | FAIL (2 to 4 of 184 claimed answers wrong; they fit the shown rows, not the hidden rows) |
| P6 vs dx1/tl1 | informational: 0.5% vs 81 to 83% |

## Round 1 (before the binder fix, kept in out/round1/)
Budget-8 solved rates: RC 0.000, RC-nofb 0.005, NR-small 0.016, NR-deep 0.011. Same null picture.

## Training facts (not graded results)
- At the end of training, RC's own candidate fits the 6 shown training rows about 10% of the time (mostly easy or constant programs). Token-exact match is about 1%.
- RC's training loss (1.55) is lower than NR's (1.79 and 1.82). This is NOT evidence for recursion: half of the RC batches start from denoised truth, so the losses are not comparable.

## Limits
- **Too little training.** The loss was still falling at the end. The budget was 1,600 steps at about 1 s per step on a busy machine, so each model saw only about 51k examples.
- **Decoding is hard.** Slots are filled all at once (non-autoregressive). They are in prefix order, so one wrong node shifts everything after it.
- **Test programs differ from my synthetic data.** The test programs are the "layer" kind (long lcat chains, dead code), and my random generator only roughly matches them.
- **One seed per model.** The non-recursive baselines were not tuned. A longer run or a better decoder could change the picture; this one cannot show it.
- **Wrong claims.** The claim rule uses only the 6 shown rows, so over-fitting claims (shown rows fit, hidden rows fail) are possible. They cannot be ruled out without extra checks (for example, requiring agreement between several fitting programs on fresh inputs). I did not add such a filter after seeing the numbers.
- **Idea not built.** Per-subtree execution feedback (which sub-expression already matches the target rows) was not built. It may be the stronger form of checker feedback.
- **Machine load.** The machine ran near 100% CPU from other projects. My jobs ran at Idle priority, one process at a time, with torch threads set to 2.

## Files (all in C:\Users\ilver\Desktop\AI\rc1\)
- Model, training and variants: `rc.py`.
- Evaluation with the bm1 grader: `rc_eval.py`.
- Tables: `rc_report.py`.
- Tokenizer and parser: `lang.py`.
- Value features: `feat.py`.
- Synthetic program generator: `gen.py`.
- Node evaluator server and Python client: `exec.ts`, `execpy.py`.
- Pass lines: `PASS_LINES.md`.
- Run script (train 4 variants, then eval): `run_all.sh`.
- Round-2 results: `out/res_<variant>_test.json`.
- Logs: `out/train_*.log`, `out/eval_*_test.log`.
- Round-1 outputs: `out/round1/`.
- Data: `data/syn_train.jsonl`, `data/syn_dev.jsonl`.

## Re-run
```
cd C:\Users\ilver\Desktop\AI\rc1
python gen.py 24000 11 data/syn_train.jsonl
bash run_all.sh
python rc_report.py test
```
Node 22 or newer is needed (`node exec.ts`). Set `PYTHONUTF8=1` and `OMP_NUM_THREADS=2`.

## Next step I would try (proposals, untested)
- Add subtree-level checker feedback.
- Train much longer, or build the program as a tree top-down instead of a prefix sequence.
- Add an agreement check on fresh inputs before claiming.
