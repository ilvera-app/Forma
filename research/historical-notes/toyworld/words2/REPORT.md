# words2: words -> wish with a confirm step (toy, template sentences, NOT real English; the "person" is SIMULATED by the true program; 2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. Confirm step: the picked wish is ALWAYS shown back as K concrete cases (x,y -> value); any "no" rejects it; the next reading fitting all answers is tried; none left -> visible "can't".
2. In range (clear depth 1-4 + ambiguous depth 2-4, 1547 sentences), K=3: SILENT WRONG 0.00% (0 of 1547). Without confirm 13.3%.
3. Silent wrong by K: K=1 0.52%, K=2 0.06%, K=3 0.00%, K=5 0.00%. Answers per sentence 1.13 / 2.25 / 3.38 / 5.63.
4. K=3: visible can't 0.1%, true wish kept 99.9%, answers mean 3.38, p95 6, max 9.
5. Flag by behaviour entropy: ambiguous 92.5% flagged, clear 4.9% (words1 31% / 4.3%).
6. Reader trained 35 min CPU (12,437 steps, resumed from words1, + 60k fresh depth 1-5). Clear depth 4 top-1 wrong 26% -> 0.7%; depth 5 11.3%; depth 6 38.7% (words1 60% / 74%).
7. Deeper than training (clear 5-6, K=3): silent wrong 1.83%, can't 15.5%. Ambiguous depth 5, K=3: silent wrong 5.3%, can't 10%. Not fixed there.
8. All pass lines P1-P6 PASS (P7 report only).
9. 0 of 1547 means the true rate is probably below about 0.2% (3/n rule): a test, not a proof.
10. Template sentences + a perfect simulated person only. Nothing tested on real English or real people.

## Setup
Copied words1. Same test sets and seeds. 0 of 3,497 test/val truths in the training sets (exact match). Training 2100 s, loss 0.20 -> 0.043 (still falling). Beam k=8, floor -12, readings grouped by identical 256-cell tables. Pass lines written before the beams and the final run.

## Confirm step
Readings = beam groups by behaviour (mass = summed probability); pick = largest mass. K cases chosen greedily where live readings disagree (partition entropy gain); if they agree, where 60 one-point mutants of the pick differ most. A "no" removes the pick and every reading contradicting any answer; next pick gets K NEW cases; at most 6 rounds; then visible can't.

## Depth curve (clear, no confirm)
depth 1: 0% wrong (47); 2: 0%; 3: 0%; 4: 0.7% (true in beam 99.7%); 5: 11.3% (91.7%); 6: 38.7% (73.7%).

## Flag
Threshold 0.03 nats (validation: 92.8% / 5.3%). Test depth 2-4: ambiguous 92.5%, clear 4.9%; by maker drop-else 100%, vague 89.2%, chain 83.1%.

## Confirm results (test)
| group | K | silent wrong | can't | true kept | answers mean / p95 |
|---|---|---|---|---|---|
| clear 1-4 | none | 0.21% | 0.1% | 99.7% | 0 |
| clear 1-4 | 3 | 0.00% | 0.1% | 99.9% | 3 / 3 |
| ambiguous 2-4 | none | 34.00% | 0.0% | 66.0% | 0 |
| ambiguous 2-4 | 3 | 0.00% | 0.2% | 99.8% | 3.98 / 6 |
| MIX in range | none | 13.32% | 0.1% | 86.6% | 0 |
| MIX in range | 1 / 2 / 3 / 5 | 0.52 / 0.06 / 0.00 / 0.00% | 0.1% | 99.4-99.9% | 1.13 / 2.25 / 3.38 / 5.63 |
| clear 5-6 | 3 / 5 | 1.83 / 0.83% | 15.5 / 16.5% | 82.7% | 3.31 / 5.41 |
| ambiguous 5 | 3 / 5 | 5.33 / 2.67% | 10.0 / 12.7% | 84.7% | 4.12 / 6.73 |

## Pass lines (K=3)
P1 silent wrong <= 1% PASS (0/0/0); P2 answers mean <= 4, p95 <= 8 PASS (3.38 / 6); P3 true kept >= 90% PASS (99.9); P4 silent wrong falls with K PASS; P5 flag PASS (92.5 / 4.9); P6 depth 4 top-1 wrong <= 10% PASS (0.7); P7 deeper: report only, not fixed.

## Examples
Clear depth 4: wish `(x < 0)` vs truth `(x < y)`: case x=0,y=2 -> NO; next reading confirmed. Ambiguous dropped else read as `y`: all 3 cases NO; else 3 confirmed. Vague "smaller": strict reading rejected at x=3,y=0. Can't: wish right except one else-branch, no other reading left.

## Limits
Perfect simulated person (a real wrong "yes" would give a silent wrong). Confirming a correct wish always costs K answers. 0/1547 is a small-sample zero. Depth 5-6 weak. Same templates in train and test. Only 3 ambiguity kinds.

## Files and re-run (toyworld/words2/)
PASS_LINES.md, results.txt, confirm.py, eval2.py, train.py, grammar.py, common.py, eval.py, check_core.py, model.pkl, model_words1.pkl, beams_*.pkl, train2_fresh.pkl, logs, dev helpers.
`python train.py 2100`; `python eval2.py beams val|test`; `python eval2.py report`.
