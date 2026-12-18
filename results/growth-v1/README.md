# Transfer, retention and repository repair

[Learned patch](followup.patch) · [Simplified patch](simplified.patch) · [Blind results](scores.json) · [Learning curve](../delta-v1/curve/scores.json)

**Decision** Keep the models experimental. One real regression has an extensively tested repair after a documentation-assisted second pass. The blind run missed four boundary cases. There is still a learning plateau, and no improvement has been established on issue text alone.

## Independent repository experiment

The [harvest](harvest.json) drew 100 candidate changes from eight public projects outside the 25-repository change corpus. The owner searched fix-related commit titles, limited changes to four implementation files, required a changed test and an extractable assertion, and took up to 16 qualifying commits per project. This is a convenience sample of testable changes. The remaining commit population and test runners are not covered. The screening code skips extraction errors. Seventy-five candidates lacked a usable observed failure. [25 regressions](public.json) across six projects reproduced in isolated WASI Python and passed on the historical developer revision.

The solver saw the parent project, one failing assertion from the maintainer and up to eight passing parent assertions. No target file, developer patch or hidden tests entered the prediction interface. It ranked up to 72 proposed edits per arm using traces, generic Python edits and patterns mined from other repositories. All arms shared the proposal engine, including the mined patterns. Scratch removed the learned value weights. Frozen used the practice checkpoint. Updated used the checkpoint after learning from public coding attempts. No model was trained on the new project evaluations. The models were already selected before these projects were acquired. Probe results were cached between arms, so wall time is unsuitable for comparing these three arms.

| Check out of 25 | Scratch | Frozen | Updated |
|---|---:|---:|---:|
| Public failure repaired with visible controls | 11 | 12 | 11 |
| Additional failing developer assertion plus controls | 0 | 0 | 0 |
| Additional differential variants and controls | 1 | 1 | 1 |
| Exact changed function syntax | 0 | 0 | 0 |

All arms passed the original differential gate on the same task. The gate required at least two additional changed outcomes and two preserved controls, with all evaluated comparisons matching. [Syntax review](equivalence.json) and deeper boundary testing exposed the limitations of these local checks. The earlier [181 historical issue-text replay](../delta-v1/field/scores.json) remains at zero independently confirmed repairs. This experiment supplies a failure and does not replace that score.

## One repair in detail

The [more-itertools parent](https://github.com/more-itertools/more-itertools/tree/def2d821c0a15ede86578660e7dc48e44bad9579) rejected selections larger than the input pool even though repetition was allowed. The updated policy removed that restriction while retaining the negative-size guard. Scratch and frozen both inverted the entire condition. The updated model matched the reported example, 14 additional changed outcomes and 23 controls.

After locking predictions, a [350-case boundary audit](boundaries.json) compared results with both the [developer revision](https://github.com/more-itertools/more-itertools/commit/06f31819121eb0620d3165fda73a44cbf71b140d) and an independent Python standard library enumeration. The original implementation passed 150. Scratch and frozen passed 214. Updated passed 346, including all 319 nonempty inputs.

**Assisted follow-up.** The developer change and failing boundaries had been inspected before this follow-up was designed. The [intervention learner](../../discovery/growth_intervene.py) read the executable equivalence in the parent docstring, generated 100 examples, localized exceptions, tried constants from the function at the failing assignment and searched small trees of local truth values. This uses a documented behavioral reference. It is not a blind discovery. The learned rule and a mechanically simplified equivalent both passed the [350-case replay and 949 additional cases](challenge.json). The additional cases exclude training and previous boundary inputs. They use the same underlying specification, so they check implementation, not independent specification quality. Both artifacts matched all [10 extractable project checks](patchcheck.json). The full upstream suite was not run.

The patches are alternatives. Both apply to the historical parent, not the current upstream tree. Both are code-only and leave the old docstring's incorrect exception description unchanged. The check applied each patch separately to a temporary copy with Git line-ending conversion disabled and verified the resulting bytes. No upstream files were modified.

## Learning curve

The [relative effect learner](../../discovery/growth_rank.py) jointly estimates absolute outcomes and differences between edits within a program. Centering features and effects computes the pairwise comparison objective without materializing every pair. A verified winner is constrained to remain above each distinguishable measured failure. Identical feature vectors keep stable ordering. This protects specific decisions with a fixed catalogue, not unseen tasks or changed contexts.

Training used 282 previous generated faults plus 265 additional executed practice episodes. The independent panel contains 180 previously unused [MBPP](https://huggingface.co/datasets/google-research-datasets/mbpp) functions with seeded faults. The new panel and additional practice generator make no attempt to insert the correct repair. Only 106 of 180 panels contained a publicly passing option. All 180 count. Passing here means the available example assertions passed, not private-test correctness. The earlier 282 practice episodes used the prior generator, which could include a known inverse.

| Training episodes | 0 | 8 | 32 | 96 | 282 | 414 | 547 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Unprotected first choices | 4 | 32 | 37 | 39 | 40 | 41 | 43 |
| Protected first choices | 4 | 32 | 34 | 33 | 38 | 36 | 39 |
| Relative protected first choices | 4 | 33 | 31 | 40 | 42 | 46 | 46 |
| Relative top five | 23 | 54 | 62 | 70 | 72 | 75 | 75 |

The new learner retained every previously successful first choice on seen training panels. It lost 15 unseen first-choice successes across transitions, including eight in the second update. The final 133 training episodes yielded no aggregate gain. The 547-episode checkpoint is a separate branch, not the model credited with repository results.

[Cached selector timing](../delta-v1/latency.json) on 143 programs measured a median of 3.99 seconds for the previous agenda, 0.297 for the trained selector and 0.290 after further updates. Identical candidate lists, cached public checks, no pairing, five timed repetitions after warmup. This excludes real execution, extraction, training and storage. The new 547-episode ranker uses the same fixed-size inference matrix but has not been timed end to end. Constraint storage grows with protected comparisons.

## Recheck

From Forma with the archived local state, run these commands to recheck the sealed predictions and patches.

~~~powershell
python -B -m unittest discovery.test_growth discovery.test_delta discovery.test_joint discovery.test_process discovery.test_inductive discovery.test_partial_order
python -B -m evaluation.growth_learning grade
python -B -m evaluation.growth_score
python -B -m evaluation.growth_equivalence
python -B -m evaluation.growth_boundaries
python -B -m evaluation.growth_challenge
python -B -m evaluation.growth_patchcheck
~~~

The main risk is accepting the first edit that passes a narrow public example. The next blind test should compare candidate patches on discriminating inputs generated from the parent project's contracts before committing to one repair.
