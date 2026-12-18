# G1 PASS_LINES. Written BEFORE the final runs. Never changed after.
Test set: the M16 held-out eval items (model/m16c/out/held.pkl, real concepts of held-out graphs, size buckets <=4, 5-7, 8-12, 13-20), same sampling loop as M16b/M16c (96 samples x 4 rounds, counterexample rows, "correct" = fits all rows AND equal to true program on 150 fresh inputs).
Whole-project test: E114a setup (model/innov/e114 copy: layer set, every 5th project = 12 projects, 186 roots, hand pool OFF (NOPOOL=1), ORMEMO=1, DEC_MAX=200), learned decoder only. WRONG must be 0.

## Part 1: PORT (torch, device flag)
A1 Same weights (net_B.npz loaded into the torch net): logits equal to the numpy net on 5,000 steps, max abs diff <= 1e-3.
A2 Same weights, same 240 eval items (60 per bucket), same seeds, torch sampling vs numpy sampling: overall correct share within 2.0 points.
A3 Torch net trained from scratch (H=512, 2 layers, same real 90k items, 3 epochs, same val items): val token accuracy >= 0.594 (numpy net_B: 0.614 minus 2 points).

## Part 2: DATA FACTORY
B1 >= 500,000 kept items (all filters applied) produced in the budget; if less, FAIL and the measured rate is reported.
B2 Sample re-check of 2,000 random kept items with the SECOND evaluator (core1 evaluator B: program printed to JavaScript and run by node's own operators): 0 items with a wrong row label.
B3 Ambiguity: on 1,000 random kept items, an independent search of ALL programs of size <= 3 over the item's signature finds a program that fits all rows and is smaller than the label in <= 2% of items.
B4 Hold-out by structure: 0 exact (signature+program) matches with the held-out eval items in the training data; 0 skeleton (program with literals and variable numbers removed) matches for held-out items of size >= 8.
B5 Not trivial: share of kept items with a constant output column <= 1%; size mix reported against the held-out mix.

## Part 3: SCALING STUDY (CPU)
Grid: 3 model sizes x 3 data sizes (data 50k / 200k / 1M items drawn from factory + real), SAME fixed number of training steps per cell (so compute is equal across data sizes; compute differs across model sizes and is reported). 
C1 Held-out token loss (nats/step) falls with model size at each data size (>= 3 sizes) AND falls with data size at each model size (3 sizes). Both -> "token loss scales". Any break -> reported as FLAT / broken, not rounded.
C2 Held-out sampling-loop correct share (overall + by size bucket) at the largest data: rises across the 3 model sizes (each step up >= 0 and total gain >= 3 points). Noise level of this measure is stated (binomial).
C3 Learned-only whole-project right count (hand pool OFF) at the largest data: rises over the 3 model sizes with total gain >= 9 roots (the noise level seen in E114a). Otherwise the report says FLAT plainly.
C4 WRONG = 0 in every whole-project run. One WRONG anywhere = FAIL for C4 and shown.
C5 A fitted curve (loss vs params, vs data, vs compute) is reported with its fit quality; whether it keeps falling or flattens is stated from the fit AND from the last-step gain, not from the fit alone.

## Part 4: GPU PLAN
D1 One command `bash gpu/run_gpu.sh` (and a CPU smoke mode `bash gpu/run_gpu.sh smoke`) runs: factory -> prep -> train -> held-out eval -> whole-project eval, no new code. The smoke mode must run end to end on CPU (exit 0, writes the eval tables).
D2 Plan states: model/data size to close the 57-root gap (E114a: 109 vs 166 right), compute, GPU-hours as a RANGE, with every assumption written. If the curves are FLAT, the plan says the architecture must change first and names what to change; it does not hide this.
