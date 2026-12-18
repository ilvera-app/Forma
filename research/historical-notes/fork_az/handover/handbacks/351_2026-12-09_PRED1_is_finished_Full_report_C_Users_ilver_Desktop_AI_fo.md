time: 2026-12-09T12:19:23.441Z
source: agent-a526e2d5845e96945.jsonl
(helper output, saved verbatim; not owner text)

PRED1 is finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\pred1\REPORT.md. Pass lines were written first in PASS_LINES.md in the same folder. I appended one line to fork_az/MASTER.md section 6. Nothing else outside pred1/ was changed.

**Setup**
- Data: 10,109 real verified JS functions from the g2 units. I ran each under `node --permission` on 480 sample inputs and stored the real outputs plus law counters. 300 of 300 checked units matched the old stored hashes, so the recorder is right.
- Split: 5 folds with whole library groups held out (package, repo, owner, author or dependency link counts as one group). I then dropped 1,134 test functions that had a near-copy (4-gram overlap above 0.5) on the training side. 8,975 test functions remain.
- Forms:
  - F1: raw text tokens.
  - F2: AST structure.
  - F4: typed op graph with laws I measured myself on the builtin ops.
  - F5: JEPA-style latent, trained contrastively on training libraries only.
  - F6: hybrid of F4, F5 and F2.
  - F3 (behaviour fingerprint) is the few-shot part, since it needs revealed outputs.
- Prediction rule: copy and vote the outputs of the 10 most similar stored functions on the same input.

**Task A: predict outputs on held-out inputs (exact match %)**

| form | all inputs | informative inputs only* |
|---|---|---|
| majority constant | 11.3 | 1.1 |
| echo the input | 11.4 | 0.0 |
| nearest by name | 19.4 | 14.5 |
| F1 raw text | 19.9 | 14.4 |
| F2 AST | 19.7 | 13.8 |
| F4 typed op graph + laws | 23.4 | 16.5 |
| F5 latent | 24.9 | 19.5 |
| F6 hybrid | 26.2 [23.3,30.3] | 20.7 |
| best single stored copy (ceiling) | 59.1 | |
| run the original | 100 by construction | |

\*Informative means the real output is not just the input echoed back.

- **A1 (beat name-nearest by 3+ points, interval above 0): PASS for F6 only.** F6 minus name is +6.8 [+4.4,+10.0]. On non-trivial functions it is +4.5 [+1.6,+8.1]. F4 alone fails on non-trivial functions (+2.4 [-0.5,+6.0]). Raw text and AST are no better than the name.
- **A2 (shuffle control): literal line missed.** The shuffled control falls to 6.6, which is below majority (11.3), not "within 1 point of baseline" as I wrote.
- **Partial credit:** output type is right 72% of the time for F6, against 35% for majority and 46% for name.
- **Twin test:** this is the most important result. When I remove every stored function that behaves the same (95% or more equal outputs), exact match falls as follows:

| form | before | after |
|---|---|---|
| name | 19.4 | 12.9 |
| F1 text | 19.9 | 12.4 |
| F4 | 23.4 | 15.5 |
| F5 latent | 24.9 | 20.0 |
| F6 | 26.2 | 19.6 |

  - 58% of functions have no behaviour twin anywhere. For them every form gets only 8-10% (name 8.7, F6 10.3). For functions that do have a twin, F6 gets 47.9% and name 34.2%.
  - Most of the prediction is "I have seen this behaviour written elsewhere". The learned latent holds up best without twins.
- **Twin finding (top-1):** F6 24.8%, name 14.0%. The 2x-name line is missed (F6 is 1.8x); the 10% line passes.
- **Few-shot (A4 PASS), informative inputs, F6:**

| revealed pairs | 0 | 1 | 2 | 4 | 8 | 16 | 32 |
|---|---|---|---|---|---|---|---|
| exact % | 20.7 | 43.5 | 46.1 | 48.5 | 50.5 | 51.8 | 52.7 |

  - The first revealed pair gives +22.8 points. From k=1 onward the form prior adds almost nothing.
  - On non-trivial functions the same series is 15.0 → 34.7 → 37.4 → 40.0 → 42.4 → 43.7 → 44.8.
- **Calibration:** confidence AUC is 0.75-0.87, which passes. Raw ECE is 0.10-0.21, which fails the 0.08 line. After a cross-fitted Platt correction ECE is 0.03-0.04, which passes.

**Task B: properties of an unseen function (balanced accuracy)**
- All 13 testable labels beat the prior by 5+ points in every fold, so B1 passes. "Deterministic" is 99% true and was skipped.
- F4 (typed graph with laws) is the best single form for 8 of the 13 labels:
  - returns boolean .93
  - returns number .87
  - monotone in length .83
  - length-preserving .79
  - identity-like .78
  - idempotent .77
- F2 is best for throws-often (.75) and returns-object (.86). F1 is best for case-invariant (.73) and trim-invariant (.72). F6 is best for constant output (.75).
- The 8-class output type is right 77% of the time with F6 (majority 41%).
- Against the name baseline the gap is small for idempotent (+3), shrinks (+2) and constant (+2). It is large for return type, throws and monotone.
- Class prediction: see the twin-finding line above (top-1 24.8% vs 14.0% name; the 2x line missed).

**Data efficiency** (136 to 8,087 training functions, 38 to 2,150 libraries; 5 folds, 3 draws)
- Every form improves with more libraries.
- Exact match rises 16.7 → 24.6 for F4+F2 joined (F24). Slope is +1.36 [1.18,1.55] points per doubling, and a log-linear fit wins.
- Property accuracies saturate. Output-type accuracy tops out near 80%, and each property bends toward its own ceiling.
- Raw text (F1) and twin-finding steepen. Slope goes 1.6 → 2.15 for text exact match and 2.07 → 3.04 for twin top-1, with non-overlapping intervals, and a faster-than-log fit wins AIC by about 7.
- I do not call that compounding. F1 is still below F4 at the largest size, and the range is only 6 doublings.
- There is no exponential growth anywhere. F5/F6 curves were not run (too slow).

**Task C: continual learning** (8 stages, small multi-head net, 3 seeds, replay buffer of 400)

| arm | natural order: forgetting | shifted order: forgetting | shifted order: final score |
|---|---|---|---|
| plain fine-tune | -6.9 (nothing forgotten) | +6.5 | 59.2 |
| surprise-weighted | -5.9 | +4.0 | 62.1 |
| replay | -6.7 | -1.6 | 67.0 |
| replay + sleep (audited) | -3.6 | -1.1 | 66.0 |
| joint training (upper bound) | | | 71.3 |

- **Natural order:** later libraries improve earlier ones, so the "replay forgets 50% less" line cannot be tested there.
- **Shifted order (stages = kinds of libraries):** plain fine-tune forgets 6.5 points. Replay removes the forgetting, so that line passes. Surprise weighting alone cuts it by 38%.
- **Sleep did not help:** final 66.0 vs 67.0 for plain replay.
- **Forward transfer** is positive everywhere, about +30 over the untrained net.
- **Fresh-input audit:** 9.5% of stored labels change when 200 new inputs are used. A buffer verified only on the original 480 inputs would hold about 1 wrong label in 10.
- **Gap to joint training:** every sequential arm stays 3-5 points below joint training.

**Which storage form predicts best:** the hybrid F6, which joins the law-tagged typed graph, the latent and the AST. The latent F5 generalises best when no twin exists. The law-tagged typed graph F4 is best for properties. Raw text is no better than the function name. Nothing compounds. The wall is functions with no behavioural twin anywhere, at 8-10% for every form. One revealed (input, output) pair is the cheapest big gain.

**Not done**
- No char-CNN or transformer text model (bag of tokens only).
- No F5/F6 data-efficiency curve.
- The SYS2 picker test (optional) was not run.
- F5 is small and trained for only 12 epochs.
- Few-shot used a single prior weighting. The JEPA seed was not varied.

Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\pred1\.
- Scripts: dump.js, run_dump.py, ast.js, lawtab.js, build.py, pc.py, knn.py, jepa.py, taskab2.py, curve2.py, cont.py, leak.py.
- Data and results: data.pkl, agree.npy, res_ab2.pkl, res_curve2.pkl, res_cont_*.pkl, out/ana_*.txt.
