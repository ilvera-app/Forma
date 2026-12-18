# Words1 pass lines (written BEFORE the final test run; not changed afterwards)

Setup facts fixed before the run: training programs depth 1-4 (<= 45 nodes); "in range" test = depth 1-4, "deeper" test = depth 5-6 (never seen).
Test programs are NOT in the training set (exact tree match). k = 8 beams. Template sentences, not real English.
The probability floor rho (a beam program counts as a reading only if its probability >= rho x top-1 probability) and the baseline
threshold theta (flag if top-1 probability < theta) are chosen on a separate VALIDATION set (other seed) by one rule:
"largest ambiguous-flag rate with clear-flag rate <= 4%". Then frozen for the test.
"Flagged" = readings (beam programs above the floor) disagree on at least one of the 256 cells.

## A. Clear sentences (in range: depth 1-4, per depth)
- A1: top-1 wrong-wish rate <= 2% at every in-range depth that has >= 100 test sentences.
- A2: wrong AND not flagged (silent wrong) <= 0.5% of all clear in-range sentences.
- A3: two-sided: wish accepts the true program >= 98% (same as 1 - A1 overall); wish rejects >= 99.5% of non-equivalent mutants of the true program.
- A4 (deeper, depth 5-6): top-1 wrong <= 10%. (Expectation: may FAIL; reported anyway.)

## B. Ambiguity detection (50% ambiguous / 50% clear, in range depth 2-4; ambiguous = readings differ in behaviour)
- B1: ambiguous flagged by disagreement >= 95%.
- B2: clear flagged by disagreement <= 5%.
- B3: disagreement beats the top-1-probability baseline by >= 10 points of ambiguous-flag rate at the same (<=4% val-tuned) clear-flag rate.

## C. Resolution (order a: all agree -> done; c: top reading clearly most likely (>= 90% of the reading mass) -> pick and SHOW it; d: ask concrete cases)
- C1: silent wrong wish <= 1% of all in-range sentences (silent = wrong and neither shown nor "can't").
- C2: when the true program is in the beam: true behaviour kept 100% of the time when we ask (d).
- C3: questions on ambiguous sentences that need asking: mean <= 5, 95th percentile <= 8.
- C4: >= 30% fewer questions than random cell choice.
- C5: true program not in the beam at all <= 5% of ambiguous sentences; and reported how many of those end as visible "can't" (never counted as success).
- C6: wrong-but-shown (step c) <= 3% of ambiguous sentences.
