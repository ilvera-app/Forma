# General V2 · issue text to verified repository repair

**Result** No blind repository repair passed. Two cases were repaired in a separate, assisted development pass. The learning optimizer now continues updating without losing protected training wins, but transfer remains the bottleneck.

## Scores

| Benchmark | Existing | Experimental |
|---|---:|---:|
| [General V1, original](../contrast-v1/scores.json) | 1019/1280 (79.61%) | 1010/1280 (78.91%) |
| General V1, fresh | 1015/1280 | 1009/1280 |
| [General V2, primary](scores.json) | 0/72 | 0/72 |
| [General V2, additional](extra-scores.json) | 0/38 | 0/38 |
| [HumanEvalPack, strict](../delta-v1/recheck/scores.json) | 50/164 prior online | 52/164 |
| [New HumanEval+ sample](../delta-v1/recheck/external.json) | 43 confirmed | 43 confirmed |

These are separate task success rates. No percentage measures a fraction of intelligence. The existing V1 policy remains the default. V1 uses 32 observations and eight supplied choices. The new [contrast estimator](../../discovery/contrast_policy.py) corrected relative action values after independent practice. Original temporal choices fell from 52 to 42 of 256. The error-halving target was at most 130 errors and the candidate made 270. No model met the doubling goal. From zero verified V2 repairs, a multiplicative improvement is undefined.

**V2 definition.** No V2 specification was present in the workspace. This internal benchmark was defined and sealed before prediction. The input is an issue title, its public body and the pre-change Python source. Existing project tests are available. No gold patch, subsequent developer test or failing harness is supplied to the solver. Source runs in the restricted Python WASI guest. A report can contain example calls, stack traces and expected answers.

The [owner](../../evaluation/general2_owner.py) matched closed GitHub reports to later changes by explicit issue references, filtered unsuitable reports and excluded commits used in the previous 100-change harvest. The primary panel covers 72 reports across 13 repositories, including 29 reports from new repositories. The separate 38-report panel excludes overlapping reports, parent commits and identical briefs. It shares repositories with the first panel. Collection ended at the available pages because GitHub rate-limited some requests. The two panels used different model versions. Do not pool them into a single independent estimate. GitHub recorded later updates for 69 and 37 issues respectively. The available data cannot reconstruct the original post text exactly. Automated filters cannot rule out every solution hint or incorrect commit association.

| Stage | Primary | Additional |
|---|---:|---:|
| Reports included | 72 | 38 |
| Produced a test interpretation | 40 | 19 |
| Executed project behavior | 22 | 10 |
| Candidate failure | 10 | 4 |
| Confirmed historical change | 2 | 0 |
| Proposed edit from trained model | 2 | 2 |
| Matched later behavior on confirmed report | 0 | 0 |
| Independently verified repair | 0 | 0 |

The [grader](../../evaluation/general2_grade.py) requires a reproducible failure, matching developer behavior, preserved controls and another independent failing maintainer assertion on changed code. No reproduced example had an extractable extra failure. This limits the strict score, but even the direct-match measure was zero. Up to 96 candidates were permitted for each arm. The scratch control shares a vocabulary including rules learned from earlier projects. It resets the ranking model. Frozen and trained arms share the report reader. V2 primary used the structural ranker before the optimizer correction. The later panel tested the corrected ranker and the new synthesis rules.

## Development repairs, excluded from blind scores

After inspecting the two reproductions and the parent functions, I added [two generic edit generators](../../discovery/issue_analogy.py). These replay existing receiver transformations across related branches and lift filter conditions into rejection checks. This was informed by the observed failures. The same patches were then matched against the developer revisions in [527 local differential checks](challenge.json). They are not independent benchmark wins. No complete upstream test suite ran. Both patches were applied only to temporary copies of the historical files.

- [Marshmallow issue 2891](https://github.com/marshmallow-code/marshmallow/issues/2891) · [Generated patch](example-7.patch) · [Parent](https://github.com/marshmallow-code/marshmallow/tree/c62b9113dc0ec136eb24214b6eb6f856af8f5df3). All 171 cases matched, including 45 changed outcomes. The proposal lowercases the temporary validation string more broadly than the scheme, so behavior beyond the tested cases requires review.
- [Semver issue 529](https://github.com/python-semver/python-semver/issues/529) · [Generated patch](example-8.patch) · [Parent](https://github.com/python-semver/python-semver/tree/72aba3e5f24239a1e7e6494d4a0845c59e33559e). All 356 cases matched, including 50 changed outcomes and 10 separate parent controls preserved. The proposal evaluates the slice twice.

## Why learning stopped

The previous projection routine could interpolate almost all the way back to the last feasible checkpoint. On the structural model after 282 episodes, measured utility weights moved by about 10⁻¹⁶ despite 1,844 additional episodes. The new [optimizer](../../discovery/constrained_fit.py) minimizes regression loss using the curvature of previous observations, adds violated inequalities in batches, then checks every protected constraint. [Batched live sessions](../../discovery/constrained_session.py) separate proposals from explicit consolidation, validate snapshots and recompute scores on cached features.

| Practice episodes | 282 | 414 | 547 | 941 | 1336 | 2126 |
|---|---:|---:|---:|---:|---:|---:|
| Protected training successes | 174 | 224 | 268 | 449 | 649 | 1058 |
| Former training wins lost at update | 0 | 0 | 0 | 0 | 0 | 0 |
| Repeated holdout, first choice / 180 | 55 | 54 | 55 | 55 | 52 | 55 |
| Repeated holdout, top five / 180 | 78 | 79 | 82 | 82 | 84 | 84 |

[Training ledger](../structural-v1/restart/scores.json) · [Unprotected nonlinear comparison](../structural-v1/capacity.json). The unprotected linear model lost 93 training wins across the five updates. The corrected model still lost ten unseen wins across updates. It preserved observed successful rankings only. The first-choice learning plateau was not solved. The prior 46/180 target would need 92/180 for doubling. Only 106 panels contain a publicly passing option.

The extra practice used 1,579 new faults on existing practice programs. Repeated holdouts are development checks. The HumanEvalPack test is an adapted replay of the prior [coding protocol](../delta-v1/README.md). Two additional passes versus the prior online system are negligible. Both scored 43 on additional differential inputs, with two cases unavailable per arm. The new model attempted 3,463 public probes versus 3,630 for scratch. Query cost excludes offline candidate cache construction.

[Speed audit](../structural-v1/replay-time.json) on 180 panels measured 0.630 seconds for cold structural feature extraction and ranking versus 0.097 previously. With immutable feature reuse and changed weights, median repeated ranking took 0.011 versus 0.010 seconds. The cache stores features only and produced bit-identical scores to recomputation. Fresh input is slower. These timings exclude verification and consolidation.

## Recheck

From Forma using local snapshots and immutable archives, run the graders below. No new GitHub requests are required.

~~~powershell
python -B -m evaluation.contrast_general grade
python -B -m evaluation.general2_grade
python -B -m evaluation.general2_extra_grade
python -B -m evaluation.general2_challenge
python -B -m evaluation.structural_restart grade
python -B -m evaluation.structural_real grade
python -B -m evaluation.structural_external
python -B -m unittest discovery.test_constrained discovery.test_growth discovery.test_delta discovery.test_joint discovery.test_process discovery.test_inductive discovery.test_partial_order
~~~

**Next gate** Prioritize report interpretation and reproducible failure discovery. Evaluate it on new, time-pinned issues before increasing the edit budget. Require independent confirmation of the behavior being changed, and keep post-diagnosis experiments outside the blind score.
