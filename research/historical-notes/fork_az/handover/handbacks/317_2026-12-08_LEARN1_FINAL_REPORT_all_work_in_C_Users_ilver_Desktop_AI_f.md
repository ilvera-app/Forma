time: 2026-12-08T01:50:55.814Z
source: agent-aedb48bae5a972127.jsonl
(helper output, saved verbatim; not owner text)

LEARN1 FINAL REPORT (all work in C:\Users\ilver\Desktop\AI\fork_az\guided\learn1\; short REPORT.md is there, full text below). Pass lines were written first in PASS_LINES.md. All numbers are held-out. Part E is one seed (the 4000-step runs were not repeated). Real guesser has 3 seeds. No process of mine is left running.

VERDICT: Training on a landscape (many different programs, same behaviour) works in the EXACT world. It does NOT fix SEE1's failure on real code. Real retrieval and the real picker still FAIL. A small real gain appears (the guesser), but it comes from longer exec training alone, not from the landscape.

PART E, exact boolean world (6 variables)
- Setup: tree net, train 12,000 programs (1,200 behaviours x 10 variants). Test: 400 behaviours never seen, programs LARGER than in train.
- Test sets: deepL = larger deep variants (28 nodes, train 21), bank = natural random programs, algo = algo1 variants of other behaviours. Metric is MRR for finding the same-behaviour twin.
- Chance is about .03 / .19 / .05. Token-bag baseline is .09 / .26 on deepL / bank.

| arm (1500 steps) | deepL | bank | algo |
|---|---|---|---|
| untrained | .024 | .187 | .050 |
| root table only (SEE1 style) | .264 | .597 | .187 |
| + inner values (trace) | .335 | .728 | .258 |
| + contrastive | .431 | .710 | .270 |
| full (+cost, cheaper-of-two, masked subtree) | .410 | .707 | .243 |
| shuffled labels | .038 | .205 | .058 |
| shallow twins, same count | .039 | .445 | .060 |
| random-structure variants, same count | .222 | .833 | .316 |

4000 steps (deepL / bank / algo):
- root .406 / .710 / .287
- trace only .675 / .878 / .510
- trace+contrastive .674 / .820 / .382
- full .625 / .810 / .363
- shallow .056 / .472 / .055
- random-structure .349 / .886 / .417

- E1 PASS: multi-task beats single-task. Full minus root-only is +0.219 [0.175, 0.261] at 4000 steps. But the gain is the TRACE (values of inner parts). At convergence trace-only is as good as or better than every richer mix: full minus trace-only is -0.05 [-0.09, -0.01] on deepL and -0.15 on algo. Contrastive, cost, cheaper-of-two and masked-subtree add nothing. At 1500 steps contrastive looked useful; that was under-training.
- E2: deep variants beat shallow twins hugely (+0.57 on deepL at 4000 steps, CI far above 0). Against random-structure variants (found by random search): deep wins the big deep test (+0.28), but loses on small natural programs (-0.08) and on algo1 (-0.05). So "deep" is not better than "random but different". The clear loser is the shallow twin (it only learns to see through shallow rewrites, as in night3/a).
- E3 curve, variants per behaviour K = 1 / 3 / 10 / 30, 400 behaviours, deepL MRR:
  - deep: .067 / .069 / .323 / .442
  - shallow: .067 / .042 / .037 / .038
  - Equal total of 4,000 programs, deep: .080 / .239 / .323 / .302. Diversity helps up to about K=10 (K=10 minus K=1 is +0.24 [0.21, 0.28]), then it is flat.
  - Few data hurt: K=3 on 400 behaviours is no better than K=1.
  - The curve is a rise then a plateau, not exponential.
- E4: shuffled labels are at chance, PASS.
- Training on the algo1 helper's landscape (independent generator, 12,000 programs): algo1 held-out test .417 (full) / .521 (out+con). My landscape gets .243 / .270 there. Each generator wins on its own kind. Transfer is partial (algo1-trained gets .265 on my deepL; shallow-trained gets .04).
- Audit: all 118,773 stored training variants re-checked row by row by a second evaluator, 0 wrong (95% upper bound 2.5e-5).

PART R, real code (night2/a). Name-free graph net, trained on 2.2-2.5k real functions. Some arms also got the landscape written as JS-like graphs in the same vocabulary. Retrieval uses the same 183 questions and candidates.
- R1 retrieval FAIL: net Z MRR is .03-.10 (untrained .07), against words .329 and raw behaviour .346. Best arm was the shuffled-landscape control (.099). The landscape arm gets .041.
- R2 fusion FAIL: raw + net minus raw is +0.01 to +0.07 for every arm, including untrained (+.047) and shuffled (+.050). All CIs include 0. The gain is only tie-breaking of raw behaviour.
- R4 picker FAIL: embedding-centrality as tie-break among tied pieces, 12.3k pieces, my own re-run of the GROW1 harness.
  - T1, twin+vote with shortest wins: 39.2 (reproduced). Random tie-break 37.9. Trained arms 36.8-38.1.
  - T2 shortest 10.3. Trained arms 9.2-10.4.
  - All are at or below "shortest". The landscape arm equals its shuffled control. 70% of targets still have ties after twin+vote.
- R3 guesser (held-out functions, UNSEEN probe inputs, best baseline = majority per probe: throws .667, identity .773):
  - Exec only, 1200 steps, 3 seeds. Throws +.042 [.014, .069], +.052 [.022, .081], +.017 [-.005, .040]. Identity +.024, +.026, +.012.
  - That passes the line (>= +.02 on both heads, CI above 0) in 2 of 3 seeds. The mean is +.037 / +.021, small gains of 2-5 points, not "just correct".
  - With landscape pretrain the numbers are the same: throws +.024 / +.037, identity +.029 / +.027. A shuffled landscape gives +.034 / +.024. The landscape adds nothing.
  - Contrastive+exec mixes and contrastive-only arms fall below the baseline.
  - It is the first positive real number in this line of work (SEE1's throws line was +.014 [-.02, .05]).
- R5 (real deep vs shallow): NOT RUN. My real-rewrite arm crashed on a bug and I dropped it. Deep, shallow and shuffled landscape all tie on every real number.

Why it fails (marked as my reading, not proven): the landscape is boolean logic and real functions are strings, objects and loops, so the vocabulary overlaps only on && || != !. Checked: the landscape arm equals its shuffled control, so the controls are fine. Fusion gains are tie-breaking.

Honest limits:
- Part E is one seed, so 0.02 differences there are not safe. Gaps over 0.1 have CIs far from 0.
- Part E has 4-op tree programs only. algo1 world B (loops, tables) was not used.
- Real arms trained only 600-1200 steps with early stop; no bigger net was tried.
- The computer was shared with 4-6 other jobs.
- The cost heads trained fine (cheaper-of-two accuracy .84-1.0) but gave no retrieval gain, and I did not test them as a picker.

AID INDEX: the landscape labels are 100% self-made and exactly checked by evaluation. The only outside input is the existing real pool and the algo1 export; nothing was downloaded. No money or other machines were used.

3 best next ideas (proposals, untested):
1. Use trace-only landscape training as a fast guesser of exact small programs, checked by the interpreter (guess then verify).
2. Build string/list landscapes (algo1 world B) with real string functions as leaves, then redo R1/R3 once.
3. Drop contrastive, cost and mask; they cost compute and add nothing. Train trace longer (the 4000-step curve was still rising).

Drop this line if a trace-only net on a string/list landscape still equals its shuffled control on the 183 real questions.

Files (all in learn1/):
- PASS_LINES.md, progress.md (all rounds)
- Part E: bw.py, ew.py, ew_arms.py, ew_eval.py, tables.py, algo_data.py, audit.py
- Part R: real.py, real_prep.py, eval_real.py, picker.py
- Results: tables_E.txt, table_L.txt, cmp_L.txt, real_table.txt, logs/, res_e/, res_r/
- Not a result: res_e/E1_shufbad_s0.* is an invalid first shuffle control (bug, replaced by E1_shuf)
