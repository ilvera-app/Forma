# CLEAN1 report (2026-12-08). Short and plain.

## Verdict
The honest growth curve on audited memory is still about +5 to +6 points per doubling on T1 (twin+vote), not near zero. It is NOT lower than +4. On T2 it is small (about +1.5 to +2.2 per doubling), as before.
- Throwing out the quarantined units (bad or flaky) changes NOTHING: 38.8 vs 38.5 at all, slope +7.1 vs +7.0. The 5-7% wrong units did not make the old curve.
- Keeping only audited units (and dropping the 1,191 old pieces that PROVE1 never audited) LOSES 6.5 points at all (32.1 vs 38.5). That loss is real memory loss, not error removal: a random subset of the same size loses only 1.5.
- Copies: the T1+ and one-per-family memory (d) is 3.4k pieces and reaches 22.3 at all; a random 3.4k subset of everything reaches 26.1. The gap (-3.9, interval -8.6 to +0.7) is not proven. So I cannot say copies carried the gain; I also cannot say they did not.
- Pass line P4 FAILS for the strict audited memories (see below). I do not round that.

## What I did
- Pieces are now widened behaviour classes (probe row + 1,154 fresh answers): 10,285 new classes (grow1 had 9,948 probe rows) + the 2,447 old pieces = 12,732. Levels from PROVE1 trust.json: T1 3,017, T2 46, T0+ 6,528, Q 694 classes. Old pieces get a level only if their probe row equals an audited unit (913 T1, 224 T0+, 105 T2, 14 Q); 1,191 old pieces are unaudited ("U").
- Twin uses fresh inputs as extra questions (T2 targets only, the judge knows their fresh answers); vote counts agreement on probe AND fresh answers. Success judge is the grow1 judge (same 240 T1 + 240 T2 targets, strict removal); for T2 I also report a fresh-checked rate.
- Variants: a_wide = all; b = not quarantined; c = T1+; d = T1+ with one piece per related-copy family (families = same class, or source 4-gram overlap > 50%); K = unaudited old pieces kept, D = dropped. Control e = random subset of a_wide with the same size as the variant, 8 draws. Sizes 600, 1.2k, 2.4k, 5k, 10k, all (what the pool has). 8 draws per size, 2 at all.
- Check: a_wide find at all = 33.8, same as grow1. a_wide twin+vote at all = 38.5 (grow1 39.2): widening costs 0.7. Oracle 45.8 same.
- Pass lines were written first: PASS_LINES.md.

## Table T1, twin+vote (rebuilt %), slope per doubling 1.2k..all [95% over libraries]
| variant | pool | 1.2k | 2.4k | 5k | 10k | all | oracle | slope | random same size |
|---|---|---|---|---|---|---|---|---|---|
| a all | 12651 | 15.2 | 22.7 | 29.5 | 37.3 | 38.5 | 45.8 | +7.0 [5.3,8.6] | - |
| b_K not quarantined | 11945 | 14.4 | 23.1 | 28.8 | 36.6 | 38.8 | 45.8 | +7.1 [5.4,8.9] | 37.4 |
| b_D audited only | 10780 | 13.1 | 17.8 | 25.4 | 30.7 | 32.1 | 38.3 | +6.0 [4.6,7.4] | 37.0 |
| c_K T1+ (+unaudited old) | 5215 | 19.8 | 25.2 | 33.3 | - | 33.1 | 37.5 | +6.5 [4.7,8.3] | 30.5 |
| c_D T1+ audited only | 4051 | 17.1 | 22.0 | - | - | 25.6 | 28.7 | +4.9 [3.0,6.7] | 27.6 |
| d_K T1+ one per family (+old) | 4210 | 15.0 | 19.5 | - | - | 24.6 | 28.7 | +5.3 [3.3,7.0] | 28.5 |
| d_D T1+ one per family, audited | 3382 | 15.0 | 20.7 | - | - | 22.3 | 26.2 | +5.0 [3.1,6.7] | 26.1 |
Same for find: a +5.9, b_D +5.2, d_D +4.1 [2.4,5.8]. Vote: a +6.0, b_D +5.2, d_D +4.4. (All tables: results.md.)
Slope caution: c and d pools end at 3.4k-4k, so their slope covers only about 1.5 doublings.
T2 twin+vote at all: a 11.5, b_K 10.0, b_D 10.2, c_D 5.8, d_D 5.6; slope a +2.2 [1.4,3.1], b_D +2.2, c_D +1.5, d_D +1.5 [0.5,2.7]. Fresh-checked (also right on 1,154 fresh inputs): 10.0, 9.2, 9.2, 4.6, 4.2: about 1 to 1.5 points of the T2 "successes" are false twins/judge luck.

## How much of the old gain was copies / quarantine (slope a minus variant, twin+vote T1)
b_K -0.2 [-0.9,0.6] (quarantine: nothing). b_D +1.0 [0.0,2.2]. d_K +1.7 [0.0,3.5]. d_D +2.0 [0.4,3.8]. T2: all intervals include 0.
So: about 2 of the 7 points per doubling disappear in the smallest audited memory, but that memory is also smaller and ends earlier (same-size random controls are 2 to 4 points higher, intervals include 0). Copies are the best guess, not proven.

## Pass lines
- P1 PASS: b_D twin+vote +6.0 [4.6,7.4] (d_D +5.0 [3.1,6.7]).
- P2 (real gain < 3?) not on T1 (lowest +4.1 find, d_D). YES on T2: +1.5 to +2.2 per doubling. Say it: on T2 the real gain per doubling is below 3.
- P3 PASS only in the narrow sense: a minus d_D = +2.0 [0.4,3.8]; a minus b_K includes 0. Cannot split "copies" from "smaller pool".
- P4 FAIL. Audited vs random same size at all (twin+vote T1): b_K +1.3 (ok), c_K +2.7 (ok), b_D -4.9 [-10.7,-0.4] FAIL, c_D -2.0, d_K -3.9, d_D -3.9 (points below -1, intervals include 0 = fail by my line, not proven worse). Reason for b_D: the unaudited old pieces are the most useful ones; the audit simply did not cover them.
- P5 PASS at the line (hand check, my reading, 20 per variant): a 15/20, b_D 15/20, c_D 14/20 (70%), d_D 14/20 (70%). Flags: probe coincidences (different job, same answers: e.g. flow replaceInArray vs enclose, nanomatch not vs toPath), Node path ports and library forks. The copy filter does not remove those. See handcheck.md, handcheck_raw.txt.
- P6 MIXED. False friends (lost/gained, twin+vote T1, 2.4k to all): a 5/42, b_K 7/38, b_D 1/38, c_K 4/17, c_D 1/2, d_K 1/10, d_D 1/2. 5k to all: a 6/20, b_K 2/19, b_D 2/10. b_K loses 2 more than a (small numbers). Audited memory does not clearly remove false friends. T2 2.4k to all: a 2/21, b_K 0/17.
- P7 PASS: picker gap oracle minus twin+vote at all: a 7.3, b_K 7.1 [3.4,10.9], b_D 6.2, c_D 3.1, d_D 4.0 (smaller than a, because small pools have lower ceilings). Picker gain over find at all: a +4.7, b_D +5.0, d_D +2.3.

## Limits (plain)
- 1,191 of the 2,447 old pieces (the 2x-more-useful pool) are unaudited; "D" drops them, "K" keeps them. A fair audit of them is NOT RUN (needs node runs: not done tonight).
- T1 targets are old pieces without fresh answers, so fresh questions only help T2. T1 success judge is the probe judge.
- Families: source overlap > 50% plus same class; same-repo/author/dependency links across different classes are NOT used (NOT RUN).
- 8 draws per size, 2 at all. Class level = best member level (one T1 member lifts its class). Old duplicate rows count as separate pieces (as in grow1).
- Not run: BUILD, repair, K2, embeddings picker.

## Files
fork_az/guided/clean1/: PASS_LINES.md, build_clean.py (pieces.json, H2.npy, HF.npy), harness2.py, run_clean.py, analysis2.py, results.md (all tables), res2_p1/p2/p3.json, handcheck.md, handcheck_raw.txt, logs. Nothing in grow1/, prove1/, g2/ changed (read only, copies made). No processes left running.
