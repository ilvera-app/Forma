# AR3 PASS_LINES (written BEFORE any test-split run; not changed after)

## Setup fixed now
- Benchmark: bm1 (real, made before this test). Family T3 (two JS functions: same on the domain or not). T4 (bug or not) only if time allows, same rules.
- Model: the AR2 bridge, code copied from ar2 (extract.py, pca.py, model.py, train.py) into ar3. Frozen WHOLE Qwen2.5-Coder-0.5B (layers 0-13), per-token states of layers 5/9/13, PCA 512 (fit on train tokens of that arm), Q-Former 4 queries per node, concept-graph core, 4 rounds. Verdict read from node 0, last round.
- Arms: DONOR / SCRAMBLED (same tensors, entries shuffled) / HAND (hand token features + hashed token embedding). Same data, same steps, same seeds.
- Data: train on bm1 `train` only (T3: each train item also seen with A and B swapped; same label). Epoch and any setting picked on bm1 `dev` only. `test` is run ONCE, at the end, with the chosen settings. Splits are by generator family (bm1 rule), so test families are never seen in training.
- Seeds: at least 2 per arm (3 if time). Score per item = mean over seeds of right/wrong; arm differences are PAIRED over the same test items (SE of the mean per-item difference).
- The model gives only a verdict, no counterexample. So:
  - LABEL ACCURACY = share of items with the right same/different verdict (main number for the lines below).
  - FULL T3 SCORE = bm1's own grader (`python grade.py --grade t3 test answers.jsonl`). A "different" answer without a counterexample scores 0 there. So the full score can only come from "same" items. Full T3 credit needs a counterexample, which this model cannot make.

## Lines (T3; T4 the same with "bug / no bug")
- Q1 (donor knowledge is used): DONOR label accuracy > SCRAMBLED by more than 2 paired SE on test.
- Q2 (beyond hand features): DONOR label accuracy > HAND by more than 2 paired SE on test.
- Q3 (beats the trivial line): DONOR label accuracy > 0.50 (always-same) by more than 2 binomial SE on test.
- Q4 (reference only, expected to FAIL): DONOR full T3 score vs random testing 0.92 (no AI, runs code). Reported, not claimed.
- A gap under 2 SE is called "no difference". A missed line is reported as missed, with the number.
- Per-difficulty (easy / medium / hard) numbers are shown. Warning fixed now: in bm1 T3 the difficulty label correlates with the answer (easy = almost all "different", medium = almost all "same"), so per-difficulty accuracy mostly shows the verdict bias, not skill.
- Before trusting numbers: look at 5 right and 5 wrong test answers by eye.

## Settings chosen on dev (added before the test run)
Grid tried on dev, seed 0, all 3 arms: A = LR 6e-4, 40 epochs; B = LR 3e-4, 20 epochs (d=192, 4 rounds both). Dev label acc A: donor .657 / scram .643 / hand .657; B: .671 / .614 / .657. All gaps on dev are under 2 SE (no difference). Chosen: B for every arm (same mean, half the cost). Final: seeds 0, 1, 2, TEST=1.
T4: no separate grid (time). Same setting B, epoch picked on T4 dev, seeds 0-2. Label for T4 = bug / no bug (bm1 full score also needs a bug input, which this model cannot make).
