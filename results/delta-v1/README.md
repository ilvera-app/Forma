# Consequence learning and retention

**Research decision** Keep the coding checkpoint opt-in. The experimental model repairs more isolated functions than the previous system. It has not demonstrated reliable cross-project repair or lossless generalization.

## What changed

[The model](../../discovery/consequence_space.py) learns three outcomes for an intervention, the fraction of failures repaired, the fraction of passing checks broken and whether the entire public suite passes. It accumulates XᵀX and XᵀY for regularized least squares. The features include the edit, its local syntax and execution coverage. A fixed nonlinear feature map and utility weights (0.30, −0.25, 0.65) are engineering choices.

For a previously top-ranked passing edit a and measured failing rival b, the update must keep (xₐ − xᵦ)ᵀWu above a positive margin. Projection adjusts the utility direction while allowing other predictions to move. This protects specific decisions with a fixed feature map and candidate order. It does not preserve all old predictions, candidate sets, new-world accuracy or optimality.

[The search](../../discovery/consequence_search.py) adapts its next probe to observed repairs and regressions, tries complementary edits together and requires public verification. [The live session](../../discovery/delta_memory.py) accepts an isolated verifier callback, persists weights and checks snapshots on restart. The caller supplies the code and public tests. This is a research API, with one writer per journal. The editor was unchanged. General reasoning uses its existing frozen policy. This avoids destructive updates but adds no learned coding knowledge to that policy.

## Results

| Test | Control | Candidate |
|---|---:|---:|
| [Original decisions, before and after](general/scores.json) | 1019/1280 | 1019/1280 |
| New decisions, before and after | 998/1280 | 998/1280 |
| [HumanEvalPack, audited](repairs/scores.json) | 41/164 previous, 41 scratch | 50/164 |
| [Additional HumanEval+ checks](repairs/external.json) | 35 previous, 32 scratch | 41 confirmed, 3 unresolved |
| [QuixBugs, uncached](live/scores.json) | 6/31 previous, 8 scratch | 8/31 |
| [Historical repository issues](field/scores.json) | 0/181 previous | 0/181 |

The full original and fresh choices and predicted effects matched exactly across both runs. Original sequence accuracy remained 52/256. General benchmark wall times varied under competing workloads. No general speedup is established.

**Coding detail.** The 164-function test reused the [earlier public examples and private checks](../joint-v1/README.md) from [HumanEvalPack](https://huggingface.co/datasets/bigcode/humanevalpack). Predictions were sealed before grading. The previous study informed the design, so this is a repeated benchmark. Only public checks informed online learning. The 40-query limit counts requested programs. Offline cache construction, including coverage, is extra work. There were 67 submitted patches, 56 full passes and 50 passes with a distinct previously failing input and contract checks. One task had a grading limit and counted as a failure. The system gained 16 and lost 7 compared with the previous model. The paired 95% bootstrap interval for the difference includes zero. Against scratch it gained 13 and lost 4.

The candidate without protection also scored 50. Protected frozen scored 48. The two-task online gain is negligible. Active search versus fixed order scored 50 versus 44, but these comparisons also change online updating. Only one successful combined edit survived. No successful online repair used a Git-induced rule.

[HumanEval+ v0.1.10](https://github.com/evalplus/humanevalplus_release/releases/tag/v0.1.10) was acquired after the repair locks. The grader compared the submitted code against the reference on up to 64 additional sampled inputs per previously accepted task, excluding observed public arguments and limiting input representation length. The online model completed 3,008 comparisons across 47 programs. Six patches failed. Three programs hit resource limits. A [separate bounded retry](repairs/bounded-retry.json) passed all three with integer magnitudes at most 1,000. They remain unresolved at the original scale. These are local adaptations, not official leaderboard scores.

[QuixBugs](https://github.com/jkoppel/QuixBugs/tree/4257f44b0ff1181dedaedee6a447e133219fcebf) used the same 31 JSON programs, public split, 128 individual checks and hidden checks. Three interleaved repetitions gave median suite times of 15.76 seconds previous, 10.15 scratch, 10.05 frozen and 10.53 online, excluding setup and grading. Checks decreased from 2,395 to 1,762. Gains over the previous implementation also occur without training. Some incomplete budget-exhausted episodes provide no updates. The historical replay used the old issue reader, effect-based ranking and original strict grader. It produced 5 proposals and 2 direct matches. Only 12 reports reproduced. The cached histories overlap the source of the grammar, so the historical replay is not a clean project holdout.

## Learning curve and forgetting

[Practice](fit.json) used [MBPP](https://huggingface.co/datasets/google-research-datasets/mbpp) with generated faults and executed outcomes. Name and normalized syntax filters reduce overlap, without guaranteeing semantic disjointness. The practice generator can include an inverse repair when expressible. First-choice wins on 48 held-out practice tasks were 3, 19, 18, 20 and 22 after 0, 8, 32, 96 and 282 episodes. That early jump did not transfer to first-guess success on human bugs. The online system solved only 3 of 164 on its first probe.

[Initial protection](memory.json) retained 2,521 inequalities through 9,121 observations. [Stress testing](stress.json) revealed that a single indistinguishable rival discarded every constraint for a decision. The [tie-aware repair](../../discovery/delta_memory.py) omits only identical feature differences, preserving the remaining inequalities. [Second stress test](stress-v2.json) repeated the 12 diagnostic orders and added 12 new ones. In the new orders, cumulative transitions from a first-choice success to a failure on seen practice problems fell from 297 to zero. On unseen problems both versions lost 68. These are loss events across checkpoints, not distinct tasks. On all 24 orders final unseen means were 22.125 protected versus 24 unprotected out of 48. The tie correction was tested separately after the coding scores were locked.

[Rule transfer](rule-scores.json) learned token transformations from 4,166 changes across 15 repositories. Three repositories were reserved for validation and seven held out. Input skeletons were deduplicated. Given the exact statement to change, top-40 matches increased from 6 to 39 of 683, with 10 first choices. Fix-related titles yielded 11 of 174 in the top 40. This is exact text-token reconstruction, not executable bug repair. [Rule generation](rule-time.json) took 6.04 seconds versus 2.40 for syntax, a remaining speed regression.

## Verification

Run from Forma with the existing local archives.

~~~powershell
python -B -m unittest discovery.test_delta discovery.test_joint discovery.test_process discovery.test_inductive discovery.test_partial_order
python -B -m evaluation.delta_general grade
python -B -m evaluation.delta_memory
python -B -m evaluation.delta_stress2
python -B -m evaluation.delta_transfer grade
python -B -m evaluation.delta_human grade
python -B -m evaluation.delta_external
python -B -m evaluation.delta_live grade
python -B -m evaluation.delta_field_grade
~~~

All 22 tests passed. The next gate is a repository-disjoint trial where Forma discovers the failing case itself and verifies preserved behavior. Frozen, scratch and online runs must share the same search budget. A one-point gain is negligible.
