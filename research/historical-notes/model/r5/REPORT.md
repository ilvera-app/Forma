# R5: thinker trained on ALL real data, tested on NEVER-SEEN repos (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/SUMMARY_TABLES.md: matches. 3 seeds each.)

## Summary
1. Trained on 4,077 real graphs (63 repos); tested on 10 whole repos never seen (just, js-yaml, ts-pattern, chroma-js, ky, dayjs, d3-scale, dequal, superstruct, change-case).
2. HONEST number (concepts with NO twin in train): statement prediction F1 58.2 vs frequency 49.7 (+8.5; line +10 FAIL); with 2 shown 59.1 vs 48.4 (PASS). Non-trivial statements only: 27.6.
3. Concepts WITH a twin: 79.7: twins inflate scores a lot (57% of held-out concepts have one).
4. MORE REAL DATA helps twins (69 -> 76 -> 80) but barely helps NEW concepts (55.6 -> 55.6 -> 58.2): it learns to RECOGNISE known kinds, not to understand new ones.
5. The whole-project model (m10) on real: no-twin F1 65.4 but its top-1 equals a "frequency by output type" baseline; its data curve is flat.
6. USES (which functions it calls) on unseen repos: FAIL (recall ~0 at 40% precision).
7. Kind 86% (closure recall 40%: FAIL); REJECTS 81 vs 49 (PASS).
8. Callback behaviour in new repos: essentially unknown to the model (F1 0 in examples).

## Files (model/r5/)
PASS_LINES.md, r5lib.py, sharpen5.py, uses5.py, kind5.py, m5.py, summ5.py, out/ (SUMMARY_TABLES.md).
