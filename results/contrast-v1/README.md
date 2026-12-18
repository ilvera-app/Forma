# Active observation, prediction and repository repair

[Interactive scorecard](scorecard.html) · [General V1 results](scores.json) · [General V2 replay](../general-v2/sense-scores.json) · [New issues](../general-v2/reserve-scores.json)

**Decision.** Keep the original fixed-input policy. Targeted sensing gives a large advantage on observable simulations. The 90% fixed-input goal and 25% issue-only goal were missed. These scores do not establish a doubling of general intelligence.

## Fixed and expanded information

Each V1 task has 32 examples, eight candidate actions, eight effect bits and two judgments. The first experiment trains an adjustment based on relative differences in predicted behavior, cue similarity and confidence. The candidate obtained 1,010/1,280 on the original, down from 1,019, and 1,009/1,280 versus 1,015 on an independent draw. It introduced six extra constraint violations on the original. It was rejected. The following experiments use the previous checkpoint.

[Fixed-budget pilot](sensors/scores.json) on a separate 1,280 fresh cases gave 1,028 correct with no probes, 1,078 with 624 random probes, 1,137 with 96 targeted probes and 1,231 with 624 targeted probes. This experiment and the replication below change the task interface. They cannot be counted as V1 wins.

[Adaptive replication](adaptive/scores.json) used three panels of 1,280. The planner starts with one-coordinate changes near the choices, estimates reliability from other observations of the same intervention and can ask for paired changes near disputed predictions. It may stop at 0, 96, 192 or 384 probes. The sensor delivers effect vectors only. An evaluator-side check forbids every original observation, all eight candidates and previously queried points. The grader sees hidden judgments only for scoring. No weight update uses a test answer. No external model or internet search supplied solutions. The sensor is an additional capability provided by the simulation.

| Panel | Fixed | Random cap 384 | Targeted cap 192 | Targeted cap 384 | Mean probes, cap 384 |
|---|---:|---:|---:|---:|---:|
| Original | 1019 | 1033 | 1190 | 1207 | 165.45 |
| Fresh | 1019 | 1044 | 1194 | 1218 | 166.28 |
| Alternate rules | 790 | 916 | 1237 | 1242 | 203.85 |

On fresh cases, targeted sensing fixed 210 original errors and introduced 11 new errors. Temporal choices rose from 57/256 to 213/256. Random probing used 184.43 extra observations per problem versus 166.28 for targeted probing. Nearby interventions can be extremely informative on these structured binary tasks. The improvement does not imply the same gain on text, arbitrary dynamics or software repairs. The new [optional API](../../discovery/observable_mind.py) defaults to zero extra observations. Only supply a callback when experiments are safe, deterministic and resettable.

## Issue-only evaluation

The [72-report replay](../general-v2/sense-scores.json) uses the same denominator and strict grading as [the prior V2 study](../general-v2/README.md). Previously inspected reports make this a development replay. The new reader extracted plans for 43, ran 25, found 9 candidate failures and reproduced one historical change. One proposal matched the direct outcome. No independent maintainer assertion confirmed it. The stronger expectation reader lost one prior reproduction because an exception prevented value comparison. The subsequent live adapter falls back to the original crash evidence and checks the stronger value on replay.

The [30-report reserve](../general-v2/reserve-cases.json) excludes earlier issue IDs, briefs, base revisions and fixing commits. The repositories overlap prior research. All reports have later GitHub activity, so original wording at fix time is uncertain. This is an internal holdout from cached public data, primarily Boltons. The GitHub rate limit prevented a larger acquisition. No report was removed for failing to run. The new reader found 18 plans, ran code for 14, proposed five failures and reproduced two. The trained arm had no direct or strict repair. Scratch matched a change on generated variations but lacked a separate maintainer check. The new observations included parent test and documentation retrieval, execution traces, adapted inputs from reports and contrasting successful calls. The classifier, synthesis and probe mechanisms include hand-designed rules.

### Assisted follow-ups

After inspecting issues, I implemented transformations for receiver normalization, lifted predicates, type-set extension and conditional expressions. The [live repository API](../../discovery/repository_mind.py) produced identical edits for the four [development examples](../general-v2/live-smoke.json). No credit is added to either blind score. Historical patches were applied in temporary copies. The upstream projects and default editor are unchanged.

- [Marshmallow 2891](https://github.com/marshmallow-code/marshmallow/issues/2891) · [Patch](../general-v2/example-7.patch) · 171 differential matches. The patch also changes the case of the temporary string used for validation.
- [Semver 529](https://github.com/python-semver/python-semver/issues/529) · [Patch](../general-v2/example-8.patch) · 356 differential matches. The proposal performs the slice twice.
- [Semver 244](https://github.com/python-semver/python-semver/issues/244) · [Patch](../general-v2/reserve-2.patch) · 336 differential matches. The report explicitly suggests extending the allowed types.
- [Semver 344](https://github.com/python-semver/python-semver/issues/344) · [Patch](../general-v2/reserve-27.patch) · 70 differential matches. Also passed an additional maintainer assertion in the post-diagnosis replay.
- [Num2words 184](https://github.com/savoirfairelinux/num2words/issues/184) · [Patch](../guard-v1/paired-16.patch) · A separate development transfer found a guard shared by sibling implementations, ignoring unused optional parameters. The original single-file attempt failed the strict multi-configuration test. Transferring to both report-named configurations [matched six changed outcomes and preserved fourteen controls](../guard-v1/paired-scores.json).

These are bounded behavior checks against later repository revisions, not full test suites or upstream-ready releases. See the [original](../general-v2/challenge.json) and [reserve](../general-v2/reserve-challenge.json) sweeps.

## Plateau and speed

[Structural features](../../discovery/structural_growth.py) encode changes in syntax and variable use alongside traces. On a repeated development panel of 180 generated faults, first-choice wins improved from 46 to 55. Only 106 candidate sets contain a passing edit. The original projection became nearly stationary after 282 episodes. [The replacement optimizer](../../discovery/constrained_fit.py) minimizes loss in the metric of accumulated training experience. It adds violated comparisons in batches and verifies all constraints before accepting the solution. [Restart results](../structural-v1/restart/scores.json) show continued movement through 2,126 episodes, including 1,579 additional faults from previously seen training programs.

| Episodes | 282 | 414 | 547 | 941 | 1336 | 2126 |
|---|---:|---:|---:|---:|---:|---:|
| First choice / 180 | 55 | 54 | 55 | 55 | 52 | 55 |
| Top five / 180 | 78 | 79 | 82 | 82 | 84 | 84 |
| Previous training wins lost at update | 0 | 0 | 0 | 0 | 0 | 0 |

Without protection 93 training wins were lost over five updates. Ten previously successful unseen decisions were lost across the constrained updates. These are counts of loss events. Neither the new optimizer nor an [unprotected tree ensemble](../structural-v1/capacity.json) eliminated the generalization plateau. A [batched session](../../discovery/constrained_session.py) keeps consolidation off the proposal path. [Timing](../structural-v1/replay-time.json) on 180 panels was 0.630 vs 0.097 seconds for cold structural vs prior ranking, and 0.011 vs 0.010 after reusing features with new weights. The cache stores no verdicts. Initial ranking and verification cost remain important.

The [HumanEvalPack replay](../delta-v1/recheck/scores.json) gave 52/164 versus 50 previously. Both confirmed 43 on [additional HumanEval+ inputs](../delta-v1/recheck/external.json), with two unavailable per arm. Treat the gain as negligible. These adapted benchmarks are separate from V2.

## Local reproduction

From Forma using immutable archives, no web calls required.

~~~powershell
python -B -m evaluation.contrast_general grade
python -B -m evaluation.active_sensing grade
python -B -m evaluation.sense_replay_grade
python -B -m evaluation.sense_grade
python -B -m evaluation.structural_restart grade
python -B -m evaluation.structural_real grade
python -B -m unittest discovery.test_senses discovery.test_constrained discovery.test_growth discovery.test_delta discovery.test_joint discovery.test_process discovery.test_inductive discovery.test_partial_order
~~~

The next transfer test should compare targeted and random probes in disposable project environments at equal execution cost. A real issue gives access to a buggy program. Its responses cannot be treated as the intended behavior. Independent contracts are essential.
