time: 2026-11-23T02:44:55.306Z
source: agent-a91c3ee52f3a91dd9.jsonl
(helper output, saved verbatim; not owner text)

# words2 report (toyworld/words2/). Template sentences, NOT real English. The "person" is SIMULATED: it answers with the TRUE program's output (always honest, never tired, never confused).

## Summary (10 lines)
1. Confirm step built: the picked wish is always shown back as K concrete cases (x,y -> value). Any "no" rejects it. The next reading that fits all answers is tried; if none is left, a visible "can't".
2. In range (clear depth 1-4 + ambiguous depth 2-4, 1547 sentences), silent wrong with K=3: 0.00% (0 of 1547). Without confirm it was 13.3% (top-1 only).
3. Silent wrong by K (in-range mix): K=1 0.52%, K=2 0.06%, K=3 0.00%, K=5 0.00%. Answers per sentence: 1.13 / 2.25 / 3.38 / 5.63.
4. K=3: visible can't 0.1%, true wish kept 99.9%, answers mean 3.38, 95th percentile 6, max 9.
5. Flag by behaviour entropy: ambiguous 92.5% flagged, clear 4.9% flagged (words1: 31% / 4.3%). The threshold is tuned on validation.
6. Reader trained 35 min CPU (12,437 steps, resumed from words1, old data + 60k fresh depth 1-5). Clear depth 4 top-1 wrong: 26% -> 0.7%. Depth 5: 11.3%, depth 6: 38.7% (words1: 60% / 74%).
7. Deeper than training (clear 5-6, K=3): silent wrong 1.83%, visible can't 15.5%. Ambiguous depth 5, K=3: silent wrong 5.3%, can't 10%. Not fixed there.
8. Every pass line passes (P1-P6, below). P7 is report-only.
9. The in-range silent wrong is 0 of 1547, so the true rate is probably below about 0.2% (3/n rule). This is not a proof.
10. Everything is TESTED on template sentences with a simulated person. Nothing is tested on real English or real people.

## Setup
- Copied words1 and did not edit it. Same test sets as words1: clear depth 1-6 (47+300x5 = 1547) and ambiguous depth 2-4 (600) plus depth 5 (150). Same seeds. Test and validation programs were kept out of the new training data.
- Checked: 0 of 3497 test/val truths appear in the old or the fresh training sets (exact tree match). Near-duplicates were not checked.
- Training: 2100 s CPU, 1 process. Training data = the old 60k + 60k fresh (depth mix 5/15/25/30/25% for depth 1-5, <= 45 nodes). Loss went from about 0.20 to 0.043. Loss was still slowly falling at the end.
- Beam k=8, floor -12, same as words1. No probability floor on readings: all beam programs count as readings, grouped by identical 256-cell tables.
- Pass lines were written in PASS_LINES.md before the beams and the final run. They were not changed afterwards.

## How the confirm step works (TESTED)
- Readings = beam groups by behaviour, mass = summed probability. The pick is the group with the largest mass.
- Choosing the K cases: first, greedy cells where the live readings disagree (largest gain in partition entropy). If they all agree, or cells are left over, fill with cells where small one-point mutants of the pick differ from it most (greedy cover of 60 mutants).
- The person answers every shown case with the true value, so a yes is also an answer. All shown cases count as answers.
- A "no" removes the pick and every reading that contradicts any answer so far. The next pick is shown K NEW cases. At most 6 rounds. If nothing is left: visible "can't".
- The variant "3+2 if flagged" shows 5 cases in round 1 when the entropy flag fires. It is no better than plain K=3 on silent wrong, and it asks more.

## Depth curve (clear sentences, new programs, no confirm)
| depth | n | can't | top-1 wrong % | true behaviour in beam % | flagged % |
|---|---|---|---|---|---|
| 1 | 47 | 0 | 0.0 | 100 | 0.0 |
| 2 | 300 | 0 | 0.0 | 100 | 1.0 |
| 3 | 300 | 0 | 0.0 | 100 | 3.7 |
| 4 | 300 | 1 | 0.7 | 99.7 | 10.0 |
| 5 | 300 | 2 | 11.3 | 91.7 | 41.7 |
| 6 | 300 | 8 | 38.7 | 73.7 | 77.0 |

## Flag (entropy over behaviour groups)
Threshold 0.03 nats, tuned on validation by maximising (ambiguous flagged - clear flagged). On validation: 92.8% / 5.3%, gap 87.5.

On test depth 2-4: ambiguous 92.5% (n=600), clear 4.9% (n=900).
- By maker: drop-else 100%, vague 89.2%, chain 83.1%.
- By ambiguous depth: depth 2 94%, depth 3 90%, depth 4 93.5%, depth 5 94.7%.

Other thresholds (ambiguous / clear):
| threshold | ambiguous % | clear % |
|---|---|---|
| 0.01 | 94.8 | 15.3 |
| 0.05 | 91.0 | 2.9 |
| 0.12 | 89.3 | 1.2 |
| 0.3 | 83.7 | 0.8 |
| 0.6 | 47.2 | 0.6 |

## Confirm results (test; "cant" = visible can't)
| group | K | n | silent wrong % | cant % | true kept % | answers mean | p95 | max |
|---|---|---|---|---|---|---|---|---|
| clear 1-4 | none (top-1) | 947 | 0.21 | 0.1 | 99.7 | 0 | 0 | 0 |
| clear 1-4 | 1 / 2 / 3 / 5 | 947 | 0.00 | 0.1 | 99.9 | 1 / 2 / 3 / 5 | 1 / 2 / 3 / 5 | 2 / 4 / 6 / 10 |
| ambiguous 2-4 | none (top-1) | 600 | 34.00 | 0.0 | 66.0 | 0 | 0 | 0 |
| ambiguous 2-4 | 1 | 600 | 1.33 | 0.2 | 98.5 | 1.33 | 2 | 4 |
| ambiguous 2-4 | 2 | 600 | 0.17 | 0.2 | 99.7 | 2.66 | 4 | 6 |
| ambiguous 2-4 | 3 | 600 | 0.00 | 0.2 | 99.8 | 3.98 | 6 | 9 |
| ambiguous 2-4 | 5 | 600 | 0.00 | 0.2 | 99.8 | 6.62 | 10 | 10 |
| MIX in range | none (top-1) | 1547 | 13.32 | 0.1 | 86.6 | 0 | 0 | 0 |
| MIX in range | 1 | 1547 | 0.52 | 0.1 | 99.4 | 1.13 | 2 | 4 |
| MIX in range | 2 | 1547 | 0.06 | 0.1 | 99.8 | 2.25 | 4 | 6 |
| MIX in range | 3 | 1547 | 0.00 | 0.1 | 99.9 | 3.38 | 6 | 9 |
| MIX in range | 5 | 1547 | 0.00 | 0.1 | 99.9 | 5.63 | 10 | 10 |
| MIX in range | 3 + 2 if flagged | 1547 | 0.00 | 0.1 | 99.9 | 4.15 | 8 | 8 |
| clear 5-6 (deeper) | none (top-1) | 600 | 25.00 | 1.7 | 73.3 | 0 | 0 | 0 |
| clear 5-6 (deeper) | 1 | 600 | 7.50 | 10.5 | 82.0 | 1.16 | 2 | 5 |
| clear 5-6 (deeper) | 2 | 600 | 3.00 | 14.3 | 82.7 | 2.25 | 4 | 8 |
| clear 5-6 (deeper) | 3 | 600 | 1.83 | 15.5 | 82.7 | 3.31 | 6 | 9 |
| clear 5-6 (deeper) | 5 | 600 | 0.83 | 16.5 | 82.7 | 5.41 | 10 | 10 |
| ambiguous 5 (deeper) | none (top-1) | 150 | 48.67 | 1.3 | 50.0 | 0 | 0 | 0 |
| ambiguous 5 (deeper) | 1 | 150 | 11.33 | 6.7 | 82.0 | 1.37 | 2 | 6 |
| ambiguous 5 (deeper) | 2 | 150 | 6.00 | 9.3 | 84.7 | 2.79 | 4 | 8 |
| ambiguous 5 (deeper) | 3 | 150 | 5.33 | 10.0 | 84.7 | 4.12 | 6 | 9 |
| ambiguous 5 (deeper) | 5 | 150 | 2.67 | 12.7 | 84.7 | 6.73 | 10 | 10 |

- Ambiguous sentences mostly need about 1.3 rounds: the first wish is wrong in about 41% of them and the cases show it.
- Ambiguous with K=3, mean answers 3.98, p95 6.
- Clear rows are K, 2K... exactly K answers: confirmation of a correct wish always costs K answers.

## Pass lines (K=3)
| line | result | verdict |
|---|---|---|
| P1 silent wrong <= 1% (clear / amb / mix) | 0.00 / 0.00 / 0.00 | PASS |
| P2 answers mean <= 4, p95 <= 8 (mix) | 3.38 / 6 | PASS |
| P3 true kept >= 90% (mix) | 99.9 | PASS |
| P4 silent wrong falls with K (K=1,2,3,5) | 0.52, 0.06, 0.00, 0.00 | PASS (the last two tie at 0, and the line says K=3 >= K=5) |
| P5 flag: ambiguous >= 60%, clear <= 10% | 92.5 / 4.9 | PASS |
| P6 clear depth 4 top-1 wrong <= 10% | 0.7 | PASS |
| P7 deeper 5-6 (no line, report only) | silent wrong 1.83%, can't 15.5%, answers 3.31 | not fixed |

## Examples (from results.txt, K=3)
- First wish wrong, caught, fixed (clear, depth 4): the wish had `(x < 0)` where the truth had `(x < y)`. Case x=0,y=2 gave 1, the person said NO (true 0). The next reading was shown 3 new cases and all were yes.
- Ambiguous ("... the sum of x and y if 0 ..."): the dropped else was read as `y`. All 3 cases said NO. The next reading, else 3, was confirmed.
- Ambiguous vague ("... is smaller than y"): the strict reading was rejected on x=3,y=0 (true 1). The "at least" form was confirmed.
- Visible can't: the wish was right except for one else-branch. The case x=0,y=0 gave NO and no other reading was left. Another can't was an empty beam (answers 0).
- Silent-wrong examples in range: none exist at K=3. At K=1 the wrong wish passed its single case.

## TESTED vs PROPOSAL
- TESTED: everything above, on template sentences, with a simulated truthful person. The test sets are identical to words1's, so this is a clean comparison.
- PROPOSAL (not tested): real English; a real, sometimes wrong or tired person; whether people can read a tuple like "x=3,y=0 -> 0" (the cases are only given as numbers here); a smarter fix for depth >= 5 (tree decoder, longer or GPU training).

## Limits (honest)
- The simulated person is perfect. Real people make mistakes; one wrong "yes" would give a silent wrong.
- Confirming a correct wish always costs K answers, so a clear shallow sentence still costs 3 answers. Flag-adaptive K was not used to save answers (K=3 is the cheapest passing setting). Skipping confirmation for unflagged sentences was NOT tested.
- 0 of 1547 is a small-sample zero. I only know the rate is below about 0.2%.
- Depth 5-6 stays weak: 15-16% visible can't and 1.8% (clear) / 5.3% (ambiguous depth 5) silent wrong at K=3. Raising K to 5 helps (0.8% / 2.7%) but costs about 5.4 and 6.7 answers.
- The reader is much better than words1 mainly because of longer training with depth 4-5 data. Whether this transfers to unseen templates is untested (same templates in train and test).
- The mutant fill was lightly tuned on the validation set only (60 vs 150 vs 400 mutants made no difference, within noise).
- Only 3 ambiguity kinds. Time: training 35 min, plus about 15 min for beams and the report, one training process at a time and at most 2 processes.
- Not removed from the code: the "can't" example with an empty beam shows answers 0. That is a plain visible can't.

## Files (C:\Users\ilver\Desktop\AI\toyworld\words2\)
- PASS_LINES.md (written before the final run), results.txt (full report, including a 'visible can't' example listing), log_report.txt
- confirm.py (flag + confirm), eval2.py (beams + report), train.py, grammar.py / common.py / eval.py / check_core.py (copied from words1)
- model.pkl (new), model_words1.pkl (the old start), beams_val.pkl, beams_test.pkl, train2_fresh.pkl, log_train.txt, log_beams_*.txt
- dev.py, dev2.py, dev_results.txt, beams_val_words1model.pkl (development helpers on the OLD model's validation beams only; the test beams were never used for development)
- Note: log_report.txt shows an earlier crash trace at its end only in an earlier run; after the fix (`r.get('log', [])`) the final rerun completed and results.txt is the finished file.

## Re-run
From toyworld/words2/ with `%LOCALAPPDATA%\Programs\Python\Python312\python.exe`:
- `train.py 2100` (resumes from model_words1.pkl; overwrites model.pkl)
- `eval2.py beams val` and `eval2.py beams test` (about 5 min each, can run in parallel)
- `eval2.py report` (about 4 min, writes results.txt)

