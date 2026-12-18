# PRED1 report (2026-12-09). Short, plain. One seed set, every number from my scripts (look at the examples before trusting).
Question: which way of STORING a function lets us predict what it does on NEW inputs, without running it, and does it keep getting better?

## Setup (pass lines were written first: PASS_LINES.md)
- Data: 10,109 real verified JS functions (g2 units, one text input) from 2,150+ libraries. I ran each one under `node --permission` (no writes, no child processes, no network) on 480 sample inputs and stored the REAL outputs + law counters. 300 of 300 checked units gave the same answers as the old stored hashes (so the recorder is right). 200 extra fresh inputs were run too (audit).
- Split: 5 folds, whole library groups held out (same package / repo / owner / author / dependency link = one group; 1,769 groups, biggest has 1,913 functions). Then every test function with a near-copy (4-gram overlap > 0.5) in the training side was dropped: 1,134 dropped, 8,975 test functions kept. The dropped ones are easy: the plain text form gets 41% on them vs 20% on kept ones, so the filter matters.
- Forms: F1 raw text tokens; F2 AST structure (acorn: node kinds, calls, control flow); F4 typed op graph with law tags (each builtin op carries laws I MEASURED on the sample: idempotent, length-preserving, case-invariant ...; return type inferred); F5 learned latent (JEPA-style: structure encoder, behaviour encoder, contrastive so equal behaviours are close; trained on training libraries only; 12 epochs, small); F6 hybrid (F4 + F5 + F2). F3 = behaviour fingerprint: only usable after you REVEAL some (input,output) pairs, so it is the few-shot part. NAME = nearest by function name (baseline).
- Prediction rule for outputs: copy the outputs of the 10 most similar stored functions on the same input, vote.
- Honest limits: forms F1-F6 are my designs; the char-CNN/small transformer for F1 was NOT built (bag of tokens only). F5 is small and short-trained. The SYS2 picker test (optional) was NOT run.

## Task A: predict outputs on held-out inputs (exact match %, 95% range over library groups)
Informative = positions where the real output is not just the input echoed back (echo is right 11.4% of the time, majority 11.3%).
| form | all positions | informative positions | non-trivial functions, informative |
|---|---|---|---|
| majority constant | 11.3 | 1.1 | 0.2 |
| echo the input | 11.4 | 0.0 | 0.0 |
| NAME nearest | 19.4 [17.9,21.4] | 14.5 | 11.1 |
| F1 raw text | 19.9 [18.4,21.9] | 14.4 | 11.3 |
| F2 AST | 19.7 [16.9,23.9] | 13.8 | 8.6 |
| F4 typed op graph + laws | 23.4 [20.7,27.2] | 16.5 | 11.1 |
| F5 latent (struct-struct) | 24.9 [22.2,28.6] | 19.5 | 13.3 |
| F6 hybrid | 26.2 [23.3,30.3] | 20.7 [17.7,25.6] | 15.0 [12.0,20.6] |
| shuffled-pairs control (F4) | 6.6 | | |
| oracle: best single stored copy | 59.1 | | |
| run the original | 100 (by construction; recorder checked) | | |
- Pass A1 (best form beats best baseline by 3 points, interval above 0): F6 minus NAME +6.8 [+4.4,+10.0] (non-trivial functions +4.5 [+1.6,+8.1]). PASS for F6 only. F4 alone: +3.9 [+1.6,+7.0] all, +2.4 [-0.5,+6.0] non-trivial: FAIL there. Raw text F1 and AST F2 are NOT better than the name (+0.5, +0.3).
- A2 control: shuffled pairs fall to 6.6, BELOW majority (11.3). It collapses, but it is not "within 1 point of baseline" as I wrote: literal line missed.
- Per-type partial credit (type match / length bucket / char overlap): majority 35/28/31, NAME 46/36/38, F1 49/40/41, F2 55/41/41, F4 66/41/44, F5 69/46/47, F6 72/48/49 (%). Forms with structure know the output TYPE far better (72 vs 35).
- Where the gain comes from (leak test: remove ALL stored functions that behave the same, at least 95% equal outputs, from memory): exact all positions NAME 19.4 -> 12.9, F1 19.9 -> 12.4, F2 19.7 -> 12.7, F4 23.4 -> 15.5, F5 24.9 -> 20.0, F6 26.2 -> 19.6. For functions that have NO behaviour twin anywhere (58% of them) every form gets only 8-10% (NAME 8.7, F6 10.3). For functions that have a twin: F6 47.9%, NAME 34.2%. So most of the "prediction" is finding the same behaviour written elsewhere; the learned latent F5 keeps most of its score without twins (best at generalising); text and name lose about a third to a half.
- Twin finding (is the top-1 neighbour a behaviour twin, 2,570 functions that have a non-trivial twin): NAME 14.0, F1 19.1, F2 18.0, F4 19.1, F5 20.9, F6 24.8 % (top-5: 31.7, 35.6, 27.8, 33.8, 35.7, 36.8). Line "twin top-1 at least 2x NAME": F6 is 1.8x: FAIL (10% line passes).
- Few-shot (reveal k pairs of the NEW function, find nearest behaviour fingerprint; informative positions, all functions): k=0 20.7 (F6) / 3.1 (no form) ; k=1 43.5 ; 2 46.1 ; 4 48.5 ; 8 50.5 ; 16 51.8 ; 32 52.7. Non-trivial functions: 15.0 / 34.7 / 37.4 / 40.0 / 42.4 / 43.7 / 44.8. Gain k=8 over k=0: +29.8 points: PASS. The first example gives +22.8 of it; the form prior only matters at k=0 (at k>=1 form F4/F6 and "no form" are the same within 1 point). Type match with 1 example: 88% (F6). All positions k=32: 58.5, about the single-copy ceiling (59.1).
- Calibration (per-input vote confidence; correct = exact): AUC F1 .75, F2 .78, F4 .83, F5 .87, F6 .86 (pass line 0.70: PASS). Raw ECE 0.10-0.21 (line 0.08: FAIL); after a cross-fitted Platt correction ECE 0.03-0.04 (PASS). So it knows when it cannot predict, but only after recalibration.

## Task B: properties of an unseen function from its form (balanced accuracy, 5 folds; chance 0.5)
| label (prevalence) | NAME | F1 | F2 | F4 | F5 | F6 |
|---|---|---|---|---|---|---|
| throws often (10%) | .62 | .70 | .75 | .75 | .69 | .69 |
| idempotent (21%) | .74 | .76 | .76 | .77 | .75 | .76 |
| length-preserving (7%) | .71 | .69 | .76 | .79 | .73 | .73 |
| shrinks (11%) | .74 | .71 | .72 | .75 | .72 | .73 |
| case-invariant (39%) | .66 | .73 | .71 | .70 | .70 | .72 |
| trim-invariant (36%) | .64 | .72 | .71 | .70 | .69 | .71 |
| monotone in length (4%) | .66 | .72 | .81 | .83 | .75 | .73 |
| constant output (12%) | .73 | .70 | .69 | .70 | .70 | .75 |
| identity-like (12%) | .72 | .73 | .76 | .78 | .74 | .74 |
| returns boolean (7%) | .86 | .84 | .84 | .93 | .91 | .91 |
| returns number (11%) | .70 | .80 | .84 | .87 | .84 | .85 |
| returns string (38%) | .74 | .83 | .82 | .84 | .83 | .84 |
| returns object/array (28%) | .69 | .83 | .86 | .84 | .84 | .85 |
| output type, 8 classes (accuracy; majority .41) | .50 | .72 | .62 | .70 | .73 | .77 |
- "Deterministic" is 99% true: not testable, skipped. B1: all 13 labels beat the prior by 5+ points in every fold: PASS. But against the NAME baseline the gap is small (idempotent +3, shrink +2, constant +2 points), large for return type, throws, monotone. Best single form per label: F4 for 8 of 13 (the law-tagged typed graph), F6 for the 8-class output type (77%).
- Output-type confidence: AUC F4 .90 (ECE .03), F6 .86 (ECE .11), F1 .80 (ECE .15).

## Data efficiency (does knowing more libraries make new libraries easier; 7 sizes, 136 to 8,087 training functions = 38 to 2,150 libraries; 5 folds, 3 draws)
F24 = F4 and F2 joined. Slope = points per doubling, interval over folds.
| curve | first -> last (%) | slope per doubling | first half / last half | best fit by AIC |
|---|---|---|---|---|
| exact all, F1 text | 9.8 -> 19.9 | 1.61 [1.46,1.74] | 1.60 / 2.15 | growth faster than log |
| exact all, F2 | 11.9 -> 19.7 | 1.26 [1.13,1.34] | 1.46 / 1.16 | log |
| exact all, F4 | 16.3 -> 23.4 | 1.06 [0.63,1.37] | 1.18 / 1.34 | log |
| exact all, F24 | 16.7 -> 24.6 | 1.36 [1.18,1.55] | 1.50 / 1.35 | log |
| exact informative, F1 / F24 | 6.1 -> 14.4 / 9.9 -> 17.7 | 1.27 / 1.29 | 1.34-1.85 / 1.45-1.36 | growth / log |
| twin top-1, F1 text | 5.6 -> 18.9 | 2.03 [1.58,2.36] | 2.07 / 3.04 | growth faster than log |
| twin top-1, F4 | 11.4 -> 18.4 | 1.08 | -0.2 / 2.15 | growth |
| output type acc, F24 | 65.1 -> 74.4 | 1.61 | 2.09 / 1.09 | saturating (max ~80) |
| property BAcc (8 labels) | e.g. throws 59.4 -> 75.2 | 0.8-2.7 | all slow down in the last half | saturating (max .76-.93) |
- Answer: yes, more libraries help every form, about +1 to +1.6 points per doubling for outputs (+1 to +3 for finding twins) and the property accuracies are bending toward a ceiling. Nothing grows exponentially. Only raw text (F1) and twin-finding show a curve that gets steeper (slope 1.6 -> 2.15, twin 2.07 -> 3.04, intervals do not overlap) and a faster-than-log fit wins by AIC (by 7, small); but F1 is still lower than F4 at the largest size and the range is only 6 doublings, so I do NOT call it compounding. F5/F6 were not run at all sizes (too slow), so no curve for them.

## Task C: continual learning (8 stages of library groups; small net with 9 heads (type + 8 properties); score = mean of type accuracy and mean balanced accuracy; 3 seeds; held-out libraries per stage; replay buffer 400)
Forgetting = score right after learning a stage minus score at the end (positive = forgot). Forward = score on the NEXT stage before learning it, minus the untrained net (about 28).
| arm | NATURAL order: final / forgetting / forward | SHIFTED order (stages = kinds of libraries): final / forgetting / forward |
|---|---|---|
| plain fine-tune | 68.5 / -6.9 / +33.7 | 59.2 / +6.5 [6.0,7.0] / +30.3 |
| surprise-weighted (only update on the 70% most surprising, weight by error) | 68.2 / -5.9 / +34.1 | 62.1 / +4.0 [3.3,5.0] / +31.1 |
| replay (400 verified items) | 68.9 / -6.7 / +33.9 | 67.0 / -1.6 [-2.1,-0.9] / +31.9 |
| replay + sleep (replay set picked by surprise AND audited on 200 fresh inputs; consolidation on the buffer, low rate) | 68.7 / -3.6 / +37.3 | 66.0 / -1.1 [-1.5,-0.8] / +33.2 |
| joint (all data at once, upper bound) | 71.6 | 71.3 |
- Natural order: nothing is forgotten, later libraries make earlier ones better (negative forgetting): libraries share their structure. The "replay forgets 50% less" line is not testable there.
- Shifted order (real forgetting, 6.5 points): surprise weighting cuts it 38%; replay removes it (and gains +1.6). PASS for the replay arms (at least 50% less and forward transfer above 0 with range). Forward transfer is positive everywhere (+30 over untrained).
- Sleep did NOT help in the shifted case: final 66.0 vs 67.0 for plain replay (no gain from consolidation: score before sleep .602, after .600). In natural order it raised forward transfer (+37.3 vs +33.9) but the consolidation did not lift earlier-stage scores more than replay. The fresh-input audit found that 9.5% of stored labels CHANGE when 200 new inputs are used: a "verified" buffer built only from 480 inputs would hold about 1 in 10 wrong labels. All sequential arms stay 3-5 points below joint training.
- Surprise-weighting alone is a partial fix, replay is the real fix; I found no extra from "sleep".

## What this says
1. Best storage form for predicting a new function without running it: the hybrid of typed-op graph with measured laws + learned latent + structure (F6): 26% exact on held-out libraries (vs 11% majority, 19% name), 72% output-type right, 77% on the 8-class type. The law-tagged typed graph (F4) is the best single form for properties (8 of 13 labels). Raw text is not better than the name.
2. The wall: if no function anywhere behaves the same (58% of them), every form gets only 8-10%. The prediction is mostly "I have seen this behaviour written differently". The learned latent is the one that holds up best when twins are removed (24.9 -> 20.0).
3. What helps most is cheap truth: one revealed (input,output) pair doubles accuracy (20.7 -> 43.5), eight reach 50.5.
4. Growth: log-straight, +1 to +1.6 points per doubling; properties saturate. No compounding. Continual: replay stops forgetting; sleep adds nothing here; the strict "brain-like" extras (surprise, sleep) are small compared with plain replay.
5. Not done: char-CNN / transformer text model, F5 data-efficiency curve, SYS2 picker test, a second seed set for JEPA. Not claimed: any gain on the picker.

Files: fork_az/guided/pred1/ (dump.js recorder, run_dump.py, ast.js, lawtab.js, build.py, pc.py, knn.py, jepa.py, taskab.py/taskab2.py, curve2.py, cont.py, leak.py; data.pkl, agree.npy, res_*.pkl; text results in out/ana_*.txt).
