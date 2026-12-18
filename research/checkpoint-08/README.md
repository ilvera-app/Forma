# Checkpoint 08 · Which experiment should Forma run?

12 December 2026 · [Independent screen and methods](protocol.md) · [Plan before evaluation](plan.md) · [Previous checkpoint](../checkpoint-07/README.md)

**Use disagreement to decide what to ask. Test rule creation next.** At 16 observations the simpler disagreement sampler cut probability error by 18.2% against random questions and by 6.3% against spreading observations through input space. The more expensive strategy we proposed did not consistently beat it. Exact prediction remains rare. We found a clear association between repeated perfect scores and which explanations the learner could express.

## What was independent?

We built a new evaluation from [CodeSearchNet](https://github.com/github/CodeSearchNet) using [a pinned Python snapshot](https://huggingface.co/datasets/code-search-net/code_search_net/tree/bd0cf261e357a3eb5c8fba490d23ec1a1cd59555/python). The earlier JavaScript data supplied no training examples here. Programs were parsed as data. The benchmark hides a real branch condition and varies its inputs independently as integers. It measures the resulting Boolean behavior under those interventions. Variables can take values that would never occur together during normal execution. This does not measure whole-program correctness, code generation or superiority to an LLM.

| Scale | Checkpoint 07 | Checkpoint 08 |
|---|---:|---:|
| Eligible tasks | 623 helper sites | 2,022 distinct conditions |
| Scoring cases | 262,612 | 1,035,264 |
| Grouping | 117 package families | 887 owners across 983 repositories |

The tasks and grouping differ, so scores are not comparable across checkpoints. Another 504 owner names were reserved before behavioral screening. They remain unscored. The collection excluded duplicate normalized syntax, matching or complementary screening patterns and exact name overlap with earlier checkpoint packages. These safeguards cannot certify that repository histories are unrelated.

We froze the policies, predictor, scoring code, manifest and probe inputs and answers before the run. The source conditions were inaccessible through the learner's interface. It could buy answers from its own pool of 128 probes and update its beliefs within that task only. The tree comparison fitted locally on the same number of purchased observations. No scoring answer was used to train, tune, select questions or adjust the methods. Forecasts were saved and hashed before generating scoring answers. This was an internal evaluation with auditable scripts. It was not independently administered. It is now a used benchmark. Future tuning on these results needs separate confirmation.

## What worked?

Each method sees the same first two examples. The main learner holds competing possible rules, each predicting true or false. After each purchased answer it downweights rules that got it wrong. At scoring time the rules vote. The simple active policy asks where the remaining votes split most evenly. The more expensive policy estimates how much an answer would change predictions at other points.

| Method | Error after 8 | Error after 16 | Error after 32 |
|---|---:|---:|---:|
| Random questions | .13186 | .11509 | .09477 |
| Spread across input values | .11764 | .10044 | .09142 |
| Spread across possible rule predictions | .11966 | .10061 | .08905 |
| Ask where votes disagree most | .11656 | **.09415** | **.08420** |
| Estimate impact on other answers | .11588 | .09439 | .08440 |
| Passive randomized trees | .16106 | .13959 | .11385 |

The metric is mean squared error of the predicted probability against the Boolean outcome, also called Brier loss. Lower is better. Average tasks within each owner, then give owners equal weight and average the two probe pools. Both pools share the same scoring inputs and tasks. No pair of pools counts as two independent benchmarks.

**Planned comparison.** At 16 probes, impact minus disagreement was +.001745 on pool one and −.001267 on pool two. Both paired ranges included zero. Impact beat random and both coverage controls on each pool over all tasks. The selection phase cost 41.31 seconds for impact versus 3.89 for disagreement over 4,044 episodes of 32 questions. This excludes forecasting, oracle execution, setup and file access.

**Follow-up comparisons.** After averaging pools, disagreement improved on random at 661 owners and worsened at 226. The paired 95% resampling range for the overall reduction in loss was .01837–.02332. Against spreading inputs it improved at 566 owners and worsened at 321, with reduction .00420–.00837. Sixteen disagreement probes gave a score close to 32 random probes. The difference range crossed zero, so we have not established equivalence or a guaranteed twofold saving.

**Harder cases.** On the 1,018 conditions with each outcome appearing on at least 25% of screening examples, disagreement reduced error by 12.7% relative to random at 16 probes. Spreading inputs scored .12099 and disagreement .12295. Neither showed a clear advantage there. The 575 owners in this subset deserve continued attention. The intervals resample owners 5,000 times and do not account for all uncertainty from the task design, probe pools or repeated comparisons.

## What limits exactness?

At 32 disagreement probes, owner-weighted accuracy averaged 90.0%. The remaining errors matter in software. Among individual forecasts assigned at least 95% confidence, 5.83% were wrong across the two runs. A vote cannot certify code.

We checked after scoring whether any single candidate in the fixed library agreed with all 512 scoring outcomes of each task. This is a retrospective diagnostic using answers, never a deployment mechanism.

| Any single matching candidate? | Perfect on both pools | Perfect on one | Perfect on neither |
|---|---:|---:|---:|
| Yes | 90 | 9 | 1 |
| No | 0 | 9 | 1,913 |

**All 90 repeatable perfect results fell among the 100 tasks with a matching rule.** A vote can sometimes succeed even if every individual rule fails. Matching a finite grid does not prove equivalence on all inputs. This association is strong enough to motivate a rule-creation experiment, without proving that missing rules explain every error.

Doubling the disagreement budget from 16 to 32 made six previously imperfect task runs perfect and spoiled seven previously perfect ones. For instance, a condition required the first value to be positive and the second to be nonzero. On one pool the student initially classified every case correctly. After 16 further observations the probability loss fell from .0632 to .0088, yet four of the 512 discrete decisions became wrong. Average confidence and exact correctness need separate checks.

## Where to invest next

Use the current benchmark for development only. When the remaining explanations all contradict an observation, let the learner propose a composition of existing operations. Compare it with the original library, a larger fixed library at the same compute budget and blind composition. Use the same probe budget and charge search time. Measure repeatable exact matches, owner-weighted loss, regressions, confidence and abstention. Freeze the design before opening the reserved owners. If both populations are too similar, also require a new independent source.

The current candidate library, search criterion and arithmetic were human-supplied. Forma has demonstrated useful question selection in this test. Discovering its own operations remains open.

## Evidence

[Scores by pool](scores.txt) · [Owner comparisons](diagnostic-results.txt) · [Exactness diagnostic](limits-results.txt) · [Oracle verification](audit.txt) · [Timing](execution.txt) · [Methods and reproducibility](protocol.md)

The scalar interpreter checked all 1,035,264 scoring answers against the vectorized evaluator. It shares the operator table, so this catches evaluation discrepancies without validating the entire abstraction. Every transcript was checked against the task and budget, and 148 sampled policies were replayed. Diagnostic scripts are [audit.py](audit.py), [diagnostic.py](diagnostic.py) and [limits.py](limits.py). The archived forecasts are in predictions.bin.gz. To verify the original run without recomputing predictions, decompress to predictions.bin before score.py and diagnostic.py. We checked the decompressed bytes against sealed.json. The run used Python 3.12.10, NumPy 2.5.5, scikit-learn 1.9.1 and psutil 7.2.2.
