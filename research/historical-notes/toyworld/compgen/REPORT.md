# compgen: does the learned split picker work on wish kinds it never saw? (toy world, 2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. In this toy: YES for all 4 shifts with the raw conv model (limit 10 points; gap 0.0 at 300 checks on every shift).
2. Wrong programs: 0 of 22,600 returned (python evaluator + both core.ts evaluators). Visible "can't": 72, explained.
3. Raw, widening to 300 checks: S1/S2/S3/S4 100/100 (shifted/control).
4. Raw, pure k=1: shifted 99.4 / 99.4 / 98.9 / 100, control 99.4 / 100 / 99.7 / 99.7 (gaps <= 0.8 points).
5. Hand-feature model: S1, S2, S4 100%. S3 is the one real failure: k=1 86.4% vs 100% control (gap 13.6), widening 98.1%.
6. Why hand S3 fails: it never saw "add 2"/"add 3" as a good split (8 of 4,364 training nodes); it picks "add 1" again and again (2,512 slips) and ends in a visible "can't". The raw model scores a split by what the child wish looks like, not by the piece's name, so it transfers.
7. Pass lines (written before the final run): W0 PASS, G1 PASS (4 of 4, raw).
8. This does NOT show ExeDec's 2-4x gap: the shifts here are weak. Do not read it as "generalises to anything".
9. The splitter_v2 models (trained on everything) score 99.7-100% on all shifted sets: the shifted wishes were never hard.
10. CPU about 70 min (8 trainings at once).

## Shifts (decided before training)
S1 no `if` with x and y together in a branch in training roots; test wishes whose smallest program has one. S2 train d* <= 2, test d* >= 4. S3 train constants 0..1 only; test >= 3 constants of value 2 or 3. S4 test from another generator (80% compound-condition if, 20% add), size 10-15. Controls: same model on unshifted wishes of the same sizes. 360 test wishes per set (S2c 314).

## Table (solved %; w300 = widen up to 300 checks)
| shift | model | shifted k=1 | control k=1 | shifted w300 | control w300 | median checks | gap w300 |
|---|---|---|---|---|---|---|---|
| S1 | raw | 99.4 | 99.4 | 100 | 100 | 15/15 | 0.0 |
| S1 | hand | 100 | 100 | 100 | 100 | 15/16 | 0.0 |
| S2 | raw | 99.4 | 100 | 100 | 100 | 16/13 | 0.0 |
| S2 | hand | 100 | 100 | 100 | 100 | 16/13 | 0.0 |
| S3 | raw | 98.9 | 99.7 | 100 | 100 | 22/15 | 0.0 |
| S3 | hand | 86.4 | 100 | 98.1 | 100 | 33/14 | 1.9 (k=1 gap 13.6) |
| S4 | raw | 100 | 99.7 | 100 | 100 | 14/15 | 0.0 |
| S4 | hand | 100 | 100 | 100 | 100 | 15/16 | 0.0 |
Wrong 0 in every row. Raw w300: every depth 100% on every shifted set. Training sizes: BASE 30,927 nodes, S1 29,007, S2 25,728, S3 4,364 (14%).

## Failures looked at
- Raw k=1 failures are the same kind as in-distribution ones (e.g. 14-part chain `2+3+3+3+if...`, picked "add y" instead of "add 3"/"if x" -> visible "can't"); the ID control has the same failure.
- Raw slip rate about 1-3% per pick; 10% on S3 (under-trained small model, top-1 0.88), rarely fatal, widening recovers all.
- Hand S3 collapse: 48% of picks slips, 2,512 of them "add 1" (one weight per piece; unseen-good pieces get very low scores).

## TESTED vs PROPOSAL
- TESTED: all numbers; failed wishes and slips checked by hand through the oracle.
- PROPOSAL: to see an ExeDec-sized gap, shift what the picker actually sees (child wish values), use a bigger library (more than 7 legal splits), harder S4, S3-style pieces never positive.

## Limits
Picker reads child wishes, not syntax, so syntax-defined shifts change its inputs only weakly. Labels from the exact oracle over the whole library. S2: after the first split deeper nodes are seen depths (transfer mostly from recursion). S4 mild. S3 raw model under-trained. One seed, 360 wishes per set. Only 7 legal splits per wish.

## Files and re-run (toyworld/compgen/)
PASS_LINES.md, dump.ts, cg.py, merge.py, summary.py, verify.ts, analyze.ts, logs, data/. `node --max-old-space-size=12000 dump.ts`; `python -I cg.py train {BASE|S1|S2|S3} {raw|hand}`; `python -I cg.py eval <labels>`; `python -I merge.py`; `python -I summary.py`; `node verify.ts`; `node --max-old-space-size=8000 analyze.ts`.
