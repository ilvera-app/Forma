# words1: words -> wish reader (toy, template sentences, NOT real English; 2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. Built: a generic description grammar (program -> English-like words, many surface variants), three ambiguity makers, a 1.2M-parameter jax seq2seq reader with grammar-constrained exact top-8 beam search.
2. Python evaluator checked against toyworld/core.ts: 500 programs, 0 mismatches.
3. Clear sentences, new programs: depth 1-2 0% wrong wish (347); depth 3 1.7%; depth 4 26%; deeper than training (5, 6) 60% and 74% wrong.
4. Mutants rejected 99.6%, but the wish accepts the true program only 91% (depth 1-4): 8.8% of top-1 wishes are wrong.
5. Ambiguity detection FAILED: frozen rule flags 31% of ambiguous, 4.3% of clear; the top-1-probability baseline did as well or better (42% / 12%).
6. A looser floor reaches 94-96% ambiguous but flags 29-53% of clear too.
7. Resolution: questions cheap (mean 1.08, 95th percentile 2) but 29% of ambiguous sentences have the true wish NOT among the readings; 15% of all in-range sentences end as a SILENT WRONG wish.
8. Works on shallow clear sentences (depth <= 3); too weak (6,500 CPU steps) for depth 4; does not generalise to deeper trees.
9. Trained twice (3000 steps tested once, then 3500 more on the same data); run 2 is final.
10. Pass lines written before the final run; most FAIL.

## Grammar sketch
Programs = core.ts trees (x, y, 0..3, add, mul, lt, if). Variants per node ("A plus B", "the sum of A and B"; "twice A", "A squared"; "A is less than B", "B is above A"; "A is at least B"; "if C then T, otherwise E", "T if C, otherwise E"; digits or number words). Clear sentences parenthesise compound operands. Ambiguity makers: drop_else (else left out), vague ("bigger" strict or not), chain (missing parentheses around add/mul).

## Model
Transformer enc 3 + dec 3, d=128, 4 heads, 1,196,032 parameters; output program in prefix order; constrained decoding (only well-formed trees <= 63 nodes); exact top-8 beam; candidates below log-prob -12 dropped; empty beam = visible "can't". 60,000 pairs (50% clear, 50% ambiguous, depth 1-4), about 25 min training.

## Results
Clear by depth: 1: 0% wrong (47); 2: 0% (300); 3: 1.7%; 4: 26.0% (3 can't, 11.3% flagged); 5: 60.3%; 6: 74.3%. In range: 8.76% wrong, 5.81% wrong and not flagged.
Detection (600 ambiguous vs 900 clear): disagreement rho=0.7 (frozen) 31.3% / 4.3%; baseline p<0.3 (frozen) 42.3% / 11.9%; rho=0.01 94.3% / 28.9%; baseline 0.9 93.3% / 31.0%. By maker at rho 0.7: drop-else 69.7%, vague 4.1%, chain 22.1%.
Resolution (rho 0.7): clear 2-4: silent wrong 8.0%; ambiguous 2-4: silent wrong 25.5% (true behaviour among readings 428/600); both 15.0%; questions mean 1.06-1.08; smart questions only 4% fewer than random. Step (c) "show" never fired.

## Examples
Right: "( the product of 3 and y ) times ( y < y )" -> ((3*y)*(y<y)), p=0.998. Wrong, not flagged (depth 4): top-1 p=0.24, right one 2nd beam p=0.089 (floor hides it). Ambiguous resolved: "3 multiplied by 1 plus y" (0.59 / 0.41, 1 question). Missed: "( y is bigger than 1 ) plus y" 76/24 not flagged.

## Pass lines
A1 FAIL (depth 4 26%); A2 FAIL (5.81% silent wrong); A3 FAIL (accepts true 91.2%) / mutants PASS (99.62%); A4 FAIL; B1 FAIL (31.3%); B2 PASS (4.3%); B3 FAIL; C1 FAIL (15%); C2 not measured separately; C3 PASS (1.08 / 2); C4 FAIL (4%); C5 FAIL (29%); C6 PASS (step c never fired).

## TESTED vs PROPOSAL
TESTED: all above, template sentences only.
PROPOSAL: train much longer / GPU (loss still falling); structural (tree/pointer) decoder for depth generalisation; tune the floor by the ambiguous-minus-clear gap or behaviour-group entropy; ALWAYS show the picked wish back as concrete cases (a wrong wish is only visible if shown).

## Limits
Template English only (same templates in train and test). Only 3 ambiguity kinds. Run-1 test results seen before training longer. Depth 1 only 47 programs. Small, under-trained model.

## Files and re-run (toyworld/words1/)
grammar.py, common.py, train.py, eval.py, examples.py, check_core.py, PASS_LINES.md, results.txt, results_run1_3000steps.txt, examples.txt, logs, model.pkl, model_run1.pkl, train_set.pkl, beams_*.pkl.
`python train.py 3000 60000`; `RESUME=1 python train.py 3500 60000`; `python eval.py beams val|test`; `python eval.py report`; `python examples.py 0.7`; `python check_core.py`.
