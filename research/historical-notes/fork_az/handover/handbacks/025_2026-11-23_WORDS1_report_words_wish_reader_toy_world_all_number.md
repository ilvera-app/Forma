time: 2026-11-23T01:53:08.769Z
source: agent-a3c16a7d761edc297.jsonl
(helper output, saved verbatim; not owner text)

# WORDS1 report: words -> wish reader, toy world (all numbers TESTED, from scripts; template sentences, NOT real English)

## 10-line summary
1. Built: a description grammar (program -> English-like words, many surface variants), three ambiguity makers, a 1.2M-parameter jax seq2seq reader with grammar-constrained exact top-8 beam search.
2. Python evaluator checked against toyworld/core.ts: 500 programs, 0 mismatches.
3. Clear sentences, new programs, depth 1-2: 0% wrong wish (347 sentences). Depth 3: 1.7%. Depth 4: 26%. Deeper than training (5, 6): 60% and 74% wrong.
4. Two-sided check: mutants rejected 99.6% (in range). But the wish accepts the true program only 91% (depth 1-4) because 8.8% of top-1 wishes are wrong.
5. Ambiguity detection FAILED. With the frozen rule, 31% of ambiguous sentences flagged, 4.3% of clear. The top-1-probability baseline did as well or better (42% / 12% at its tuned point).
6. With a looser floor the disagreement check reaches 94-96% ambiguous, but then 29-53% of clear sentences are flagged too.
7. Resolution: questions are cheap (mean 1.08, 95th percentile 2) but 29% of ambiguous sentences have the true wish NOT among the readings. 15% of all in-range sentences end as a silent wrong wish. Pass lines mostly FAIL.
8. Best-case honest reading: the grammar-constrained reader works on shallow clear sentences (depth <= 3). It is too weak (3500+3000 CPU steps) for depth 4, and does not generalize to deeper trees.
9. Disclosure: I trained twice. Run 1 (3000 steps) was tested once, was weak, then I trained 3500 more steps on the same data. Run 2 is the final result. Run 1 results are in results_run1_3000steps.txt.
10. Pass lines were written before the final run and not changed. Most FAIL. Details below.

## Grammar sketch (grammar.py; written once, generic)
- Programs = core.ts trees (x, y, constants 0..3, add, mul, lt, if). The 256-cell table is the wish.
- Per node, a random surface variant:
  - add: "A plus B", "A + B", "the sum of A and B".
  - mul: "A times B", "A multiplied by B", "A * B", "the product of A and B"; with constant 2: "twice A", "double A", "2 times A"; same operand twice: "A squared".
  - lt: "A is less than B", "A is below B", "A < B", "B is more than A", "B is above A".
  - "at least" shape (if a<b then 0 else 1): "A is at least B", "A is not less than B", "B is at most A", "B is not more than A".
  - if: "if C then T, otherwise E", "when C, T, else E", "T if C, otherwise E"; commas optional; "else"/"otherwise"; digits or number words.
- Clear sentences: compound operands in parentheses, so each sentence has exactly one reading.
- Ambiguity makers (ground truth = the program used; the reading set is known exactly; kept only if readings differ in behaviour):
  - make_drop_else: the else branch is left out (truth else is one of 6 atoms: x, y, 0..3).
  - make_vague: "bigger"/"smaller" without strict or not (readings: lt vs the "at least" shape).
  - make_chain: parentheses left out around add/mul inside add/mul ("x plus y times 2": 2 readings).

## Model (common.py)
- Transformer encoder (3 layers) and decoder (3 layers), d=128, 4 heads, 1,196,032 parameters, sinusoidal positions.
- Output = the program in prefix order. Decoding is constrained: only complete well-formed trees of <= 63 nodes can come out. Beam search keeps the exact top-8 under the model. A candidate below log-prob -12 is dropped; an empty beam is a visible "can't".
- Training: 60,000 pairs (50% clear, 50% ambiguous, depth 1-4, <= 35 nodes), 3000 steps then 3500 steps (batch 32, CPU). Training time about 25 min.
- Test sets are built with the same grammar (new random programs, never in the training set). Depth 1 has only 47 new programs.
- Test: clear depth 1-6 (up to 300 each); ambiguous depth 2-4 (600) and depth 5 (150).

## Results, final run (results.txt)
Clear sentences by depth (flagged = the 8 beams, after floor rho, disagree on some cell):

| depth | n | can't | top-1 wrong % | wrong and not flagged | flagged % | mutants rejected % |
|---|---|---|---|---|---|---|
| 1 | 47 | 0 | 0.0 | 0 | 0.0 | 100 |
| 2 | 300 | 0 | 0.0 | 0 | 0.0 | 100 |
| 3 | 300 | 0 | 1.7 | 4 | 0.7 | 99.74 |
| 4 | 300 | 3 | 26.0 | 51 | 11.3 | 98.87 |
| 5 (deeper) | 300 | 14 | 60.3 | 121 | 22.3 | 98.13 |
| 6 (deeper) | 300 | 33 | 74.3 | 160 | 24.3 | 97.24 |

- In range (1-4): 8.76% wrong, 5.81% wrong and not flagged. Wrong wishes mostly differ from the truth in a small sub-part.

Detection (depth 2-4, 600 ambiguous vs 900 clear). Rule fixed in PASS_LINES: choose on a validation set the smallest floor rho (and the largest theta) with clear flagged <= 4%. It gave rho=0.7, theta=0.3.

| method | ambiguous flagged | clear flagged |
|---|---|---|
| disagreement, rho=0.7 (frozen) | 31.3% | 4.3% |
| baseline top-1 prob < 0.3 (frozen) | 42.3% | 11.9% |
| disagreement rho=0.01 (extra, not frozen) | 94.3% | 28.9% |
| disagreement rho=0.001 (extra) | 96.3% | 52.6% |
| baseline theta=0.9 (extra) | 93.3% | 31.0% |
| baseline theta=0.8 (extra) | 76.0% | 28.1% |

- By maker, at rho=0.7: drop-else 69.7%, vague 4.1%, chain 22.1%.
- At the frozen setting the model's two readings for "bigger" are often 76/24, so a high floor hides them.
- Disagreement is NOT better than the baseline in my data: the curves are about equal.

Resolution (floor rho=0.7; order a, then c if top reading >= 90% of mass, then d ask the cell with the highest entropy):

| set | done | shown | asked | can't | silent wrong | questions |
|---|---|---|---|---|---|---|
| clear 2-4 (900) | 861 | 0 | 32 | 7 | 72 (8.0%) | mean 1.06, p95 1 |
| ambiguous 2-4 (600) | 412 | 0 | 169 | 19 | 153 (25.5%) | mean 1.08, p95 2, max 3 |
| both (1500) | 1273 | 0 | 201 | 26 | 225 (15.0%) | random baseline 1.12 -> 4% fewer |

- Ambiguous 2-4: true behaviour among the readings 428/600. NOT among them: 172 (29%). Of those, 19 end as visible "can't" and the rest are silent wrong. Many are wrong but not flagged at all.
- Ambiguous depth 5: true behaviour among the readings 36/150, silent wrong 64%.
- Step (c) "show" never fired: the flagged cases never have a top reading with 90% of the mass at this floor.
- The smart question choice is only 4% better than random because there are few readings (1-2 questions).

## Examples (examples.txt has more, real, unselected random draws)
- Clear, right: "( the product of 3 and y ) times ( y < y )" gives ((3*y)*(y<y)), p=0.998.
- Clear, WRONG and NOT flagged (depth 4, 26 nodes): the top-1 reads "(if x then 2 else x) < x" as "(if x then 2 else x)", p=0.24; the right one is the 2nd beam (p=0.089). The model is unsure, but the floor hides it.
- Clear, wrong and flagged: depth 5, true p tiny, beams all differ, outcome "can't" after 1 question.
- Ambiguous, resolved: "3 multiplied by 1 plus y": beams (3*1)+y p=0.59 and 3*(1+y) p=0.41, flagged, 1 question.
- Ambiguous, resolved: "if x multiplied by three then x plus 1": else-atoms spread over 1, 3, y... at p about 0.18 each, flagged, 1 question.
- Ambiguous, missed: "if (long cond) then y" gave else=y p=0.38 and else=1 p=0.17; floor 0.7 cut them, so a silent wrong wish.
- Ambiguous, missed: "( y is bigger than 1 ) plus y": 76/24 readings, not flagged at rho=0.7.

## Pass / fail (PASS_LINES.md; written before the final run)
- A1 top-1 <= 2% each in-range depth: FAIL (depth 4: 26.0%; depths 1-3 pass).
- A2 silent wrong <= 0.5%: FAIL (5.81%).
- A3 accepts true >= 98%: FAIL (91.2%); mutants rejected >= 99.5%: PASS (99.62%).
- A4 deeper <= 10%: FAIL (60%, 74%).
- B1 >= 95% ambiguous flagged: FAIL (31.3%).
- B2 clear <= 5% flagged: PASS (4.3%).
- B3 beats baseline by >= 10 points: FAIL.
- C1 silent wrong <= 1%: FAIL (15%).
- C2 true behaviour kept 100% when asking: not measured separately; wrong after asking 40/169 ambiguous.
- C3 questions mean <= 5, p95 <= 8: PASS (1.08 / 2).
- C4 >= 30% fewer than random: FAIL (4%).
- C5 truth not in readings <= 5%: FAIL (29%).
- C6 wrong-but-shown <= 3%: PASS (0, because step c never fired).

## TESTED vs PROPOSAL
- TESTED: everything above (reader, constrained decoding, beams, detection, resolution), on template sentences only.
- PROPOSAL (not tested):
  1. Train far longer or on GPU (loss was still falling: 0.086 at the end). Depth 4 sits right at the training edge.
  2. Make deeper generalization structural (e.g. pointer or tree decoder, relative positions) instead of hoping the transformer extrapolates.
  3. Tune rho with a different rule, e.g. maximize the ambiguous-minus-clear gap, or flag on the entropy of behaviour groups. The frozen rule picked a floor that hides real readings.
  4. Add a final confirm step: show the picked wish back (c) always, because wrong wishes are visible only if shown.

## Limits (honest)
- Template English only; the grammar and the test use the same templates. Test programs are new trees but the same word-patterns.
- The Python evaluator is checked against core.ts, but nothing else was cross-checked.
- Only 3 ambiguity kinds; for drop-else the truth is always one of 6 atoms.
- I looked at the test results from run 1 before deciding to train longer. Val and test were both used to see the problem. The frozen rule (rho, theta chosen on val) was still applied unchanged to the final test.
- Depth 1 has only 47 new programs, so no depth-1 claim is strong.
- Model is small and under-trained (6500 CPU steps total).
- A "can't" from the floor (-12 log-prob) is rare (3-33 per 300).
- Wall time: about 60-75 min, 2 processes at most at once.

## Files (all in C:\Users\ilver\Desktop\AI\toyworld\words1\)
grammar.py, common.py, train.py, eval.py, examples.py, check_core.py, PASS_LINES.md, results.txt (final), results_run1_3000steps.txt, examples.txt, log_train_run1.txt, log_train_run2.txt, log_beams_*.txt, model.pkl (final), model_run1.pkl, train_set.pkl, beams_val.pkl, beams_test.pkl.

## Re-run (use the Python 3.12 path from the task, run inside words1/)
1. `python train.py 3000 60000` (run 1; writes model.pkl and train_set.pkl)
2. `cp model.pkl model_run1.pkl`, then `RESUME=1 python train.py 3500 60000` (run 2)
3. `python eval.py beams val` and `python eval.py beams test` (can run together)
4. `python eval.py report`
5. `python examples.py 0.7`
6. `python check_core.py`

