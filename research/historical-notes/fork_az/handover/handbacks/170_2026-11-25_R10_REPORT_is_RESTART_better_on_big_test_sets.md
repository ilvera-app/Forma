time: 2026-11-25T18:02:11.247Z
source: agent-a7551eab6403fa784.jsonl
(helper output, saved verbatim; not owner text)

## R10 REPORT: is RESTART better on big test sets?

## Summary
1. Result: RESTART gives a small gain every time (+5, +6, +2 roots), but it does NOT beat the noise. PASS_LINES NOT met. Restart is NOT made the default.
2. WRONG = 0 in every run, every set, both arms (7 runs).
3. Layer set: 29 of 58 projects (every 2nd), 562 roots. Baseline 519 right, restart 524 right (+5, +0.9 points).
4. Noise: restart arm run twice with different seeds on 15 layer projects (274 roots): 258 vs 255 right, so noise is 3 roots. The pass line was a gain above 2x noise, so above 6 roots. +5 is not above it.
5. long30: all 14 projects, 420 roots. Baseline 385, restart 391 (+6). Five projects gained 1-2 roots and none lost.
6. long100: 2 of 7 projects (s211, s414), 200 roots. Baseline 192, restart 194 (+2).
7. Direction is the same on all sets: restart never lost a root in any project (the only +/- seen: 95/29 and 95/50 changed by 1 between the two restart seeds, so single-project changes are noise).
8. Restart costs time: about 1.5x on layer, 1.9x on long30, 2.8x on long100 (one long100 project with many open concepts took ~25 min).
9. Earlier bt1 find (+9/+7 on 186 roots, vs base 164) was mostly the old weaker stack. With the e155 stack (XDL, XBAN, ALPHAPOOL) the gain shrinks to about +1%.
10. Honest status: "restart helps a little" is likely but NOT shown. Baseline stays default.

## Setup
- Net: f1/runs/big_kl1_aug.pt, learned-only no-pool stack (bt1 go.sh/full.sh) plus e155 pieces ported: srv5.ts (XDL leaf, XBAN), edgegen2.ts with ALPHAPOOL, XDL/XBAN hooks in diff14.py/run14.py. Same code both arms; only BT_MODE=ctlRacc differs. Order after the hard sweep: XDL first, then restart on what is still open.
- Restart = every sampling round uses a fresh random set of 6 visible rows, 5x rounds, no training.
- 2 processes at most, Idle priority, OMP threads 2, free RAM stayed above 8 GB.

## Table (right of roots / WRONG / wall seconds summed over projects, PC was loaded, wall is rough)
| Set (projects, roots) | Baseline | Restart | Gain |
|---|---|---|---|
| layer, every 2nd (29 of 58, 562) | 519 / 0 / 4698 s | 524 / 0 / 6973 s | +5 |
| layer, every 4th (15, 274) | 254 / 0 / 2358 s | 258 / 0 / 3458 s | +4 |
| layer, every 4th, restart seed 2 | - | 255 / 0 / 2838 s | noise = 3 vs seed 1 |
| long30, all (14, 420) | 385 / 0 / 2577 s | 391 / 0 / 4875 s | +6 |
| long100, 2 of 7 (200; s211, s414) | 192 / 0 / 823 s | 194 / 0 / 2334 s | +2 |

Built-but-not-right: 0 to 2 per set (own check mostly agrees with the truth). Restart accepted 5 (layer), 8 (long30), 3 (long100) extra concepts; XDL accepted 23 / 9 / 6-7 in both arms.

## Pass lines (r10/PASS_LINES.md, written before the runs)
- P1 (layer gain > 2x noise = more than 6, and >= +5): FAIL (+5).
- P2 (WRONG 0 everywhere): PASS.
- P3 (long30/long100 not lower, one above 2x scaled noise): not lower yes; gain above scaled noise no (long30 +6 vs ~9 needed; long100 +2 vs ~4). FAIL.
- Verdict: restart NOT shown. Not made default (task part 4 not triggered).

## Current best "learned-only" numbers (baseline arm = default, same stack)
layer (every 2nd, 562 roots): 519 = 92.3%; long30 (420): 385 = 91.7%; long100 (2 projects, 200): 192 = 96.0% (only 2 of 7 projects, not comparable to E149's 4 projects, 357/400 = 89%). Restart optional: 524 / 391 / 194.

## Limits
- Not all 58 layer projects (29) and only 2 of 7 long100 projects, because the runs were slow on a loaded PC; same subset for both arms.
- Noise estimate comes from ONE repeat on 15 projects (a difference of 3, so itself uncertain). Baseline arm was not repeated with another seed.
- The 2x-noise line could be too strict for a +1% effect; a fair test of +1% needs about 2000+ roots (all 58 layer projects plus all long sets, repeated seeds).
- Restart fresh row sets only; TTT on top and argument-permutation not tested.

## Files
C:\Users\ilver\Desktop\AI\r10\PASS_LINES.md, summ.py (table maker); C:\Users\ilver\Desktop\AI\r10\loopc\ (copy of bt1/loopc + e155 srv5/edgegen2/XDL/XBAN; r.sh = runner; out\*.jsonl = per-project results: lay_base, lay_rest, lay_rest_s2, l30_base, l30_rest, l100_base, l100_rest; out\*_btlog.jsonl = restart logs).

## Re-run
cd r10/loopc; bash r.sh TAG SET STEP MODE [SEED] with SET = layer|long30|long100, STEP = every k-th project, MODE = base|ctlRacc. Examples used: `r.sh lay_base layer 2 base`, `r.sh lay_rest layer 2 ctlRacc`, `r.sh l30_rest long30 1 ctlRacc`, `r.sh l100_rest long100 4 ctlRacc`, `r.sh lay_rest_s2 layer 4 ctlRacc 2`. Then `python r10/summ.py TAG1 TAG2` (use the Python312 path from HANDOVER). Run in the same folder only (paths are absolute to r10/loopc).
