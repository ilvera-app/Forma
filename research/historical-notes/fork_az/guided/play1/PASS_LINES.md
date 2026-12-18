# PLAY1 pass lines (written 2026-12-10 09:35, BEFORE any play/learn/solve result)
Only calibration done before this: plain search (no library) on the 47 named tasks at 100k nodes solved 21 of 47 (t_plain.out); judge cross-check 24,000 checks 0 wrong (t_judge.py).

## Setup (fixed now)
- World: width-general integer programs over x, y. Given (domain knowledge = aid): leaves x y 0 1 W M; ops not neg add sub mul and or xor shl shr ltu; 4 loop combinators (doubling shift right/left, fold over bits LSB/MSB first) over a binary body.
- Behaviour fingerprint: outputs on 384 probe points at widths 4 (all 256 pairs), 8, 16, 32. Proof set for equivalences: all pairs at widths 4, 5, 6, 8 + 7,000 random at widths 12, 16, 32 (about 75k points).
- Test set (held out, NEVER stored by play: their fingerprints are forbidden in the archive): 47 named tasks (35 arity<=2 tricks from pc/tasks.py + 12 loop2/loop3-style: smear, ctz, clz, bitlen, pow, isqrt, prefix-xor-left, smear-left, popdiff, hamming, revxor, lowmask) + 40 random deep compositions (7..12 ops).
- Arms at solve time, same node budget per task (200k): PLAIN (no library), LEARNED (top-24 archive behaviours by learned part-predictor as atoms; top 3 binary + 3 unary of them also as callable blocks/loop bodies), RANDOM (24 random archive behaviours, same use), KNN (24 nearest by Hamming distance to the target, no learning), FREQ (24 most used parts in play, no learning = pure play control), SHUF (predictor trained on shuffled part labels = leak check).
- Loops: MAIN (novelty play) and NONOV (same CPU, random compositions of random archive parts, no novelty selection, same learner).

## Lines
- L1 play landscape: after the last round >= 20,000 behaviours; mean >= 3 distinct programs per behaviour over behaviours with >= 2; equivalence audit on the proof set: 0 wrong among >= 2,000 checked alternatives; independent scalar judge audit 0 wrong.
- L2 forward model (structure -> properties): beats majority baseline by >= 10 points balanced accuracy on next-round behaviours for >= 3 of 6 properties.
- L3 guide works (last round, MAIN): LEARNED solves >= PLAIN+8, >= RANDOM+5, >= FREQ+5, >= KNN+3, paired bootstrap 95% lower bound > 0 for each; SHUF not more than RANDOM+3.
- L4 cheaper search: median nodes-to-solve of LEARNED on tasks solved by both LEARNED and PLAIN <= 0.5 x PLAIN (only tasks PLAIN needs > 1,000 nodes for).
- L5 compounding: LEARNED solved count rises over rounds with slope 95% interval > 0, and LEARNED(MAIN, last) - LEARNED(NONOV, last) > 0 with bound > 0.
- L6 faster than linear: claim "faster than linear" only if the fit of solved-vs-round chooses exponential (AICc) AND cumulative CPU per solved task falls round over round. Otherwise FAIL, stated plainly.
- L7 aid falls: share of self-found nodes (atoms/blocks) in LEARNED test solutions rises from round 1 to the last round.
By construction (said now): PLAIN is the same every round (no library); a test task solved by a single atom is impossible (forbidden); solutions using atoms are verified on the proof set like all others.

## Addendum 10:35 (after first results; stated before the new runs)
- v1 runs (out_MAIN_s0 rounds 0-1 with LEAF, out_NONOV_s0 8 rounds) used K=24 parts. Diagnosis (diag.py) showed picking is the wall, so K was varied on the NONOV archive only (diag2.py): K=3000 best for LEARNED (48 vs RANDOM 36, PLAIN 33). K=3000 is now FIXED and tested on NEW runs (MAIN and NONOV rerun, tag _K3000; MAIN seed 1 if time). Same lines L3-L7 apply to the K=3000 runs. LEAF arm dropped from new runs (it lost: 27 and 23 vs PLAIN 33).
- Extra arm judged post hoc only (no pass line claim): ARCHIVE-JOIN (diag3.py), exact lookup of the archive as the right side of meet-in-the-middle, no learning.
