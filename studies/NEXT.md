# Second build · use evidence to choose what happens next

15 December 2026 · [Earlier commitments](../PLAN.md) · [Initial comparison](../evaluation/PROTOCOL.md)

## A lesson from the first whole build

On the replay after fixing new-file creation, the original experiments gave credit to 30 snippets. The independent [additional inputs](https://github.com/evalplus/mbppplus_release/releases/tag/v0.2.0) had compatible reference behavior for 22 submitted snippets. Of 12 that passed the earlier examples, seven survived exact comparison. Even one of these seven violated a method constraint. The early [EvalPlus study](https://arxiv.org/abs/2305.01210) motivated the use of additional distinguishing inputs. This is a local differential check, with strict types and numerical equality, not the official benchmark score.

A prediction and a tested candidate need separate treatment. The question is whether collecting a discriminating observation, when one exists, can change the choice before a weak candidate is recommended. That same question applies to tests, source changes, human preference and ideas about our own competence.

## Work in order

1. Preserve all prior output. The new-file recovery establishes a new baseline. Run broad stress checks before changing the representation. Separate behavioral, procedural and user-facing obligations. An unsatisfied one keeps the full task open.
2. Build an acquisition loop shared by multiple kinds of decision. Compare competing predictions. Decide which affordable next observation could distinguish them. Keep a record of what would have happened under a different choice. When there is no independent source, say which observation is missing. Never direct a simulated answer into the register of measured truth.
3. Learn transferable operations at the right level. Source has expressions, control flow, names, constraints and recurring edits. Add scoped repetition over collections and reusable transformations. A change to an unknown library should be learnable from other changes and visible context. A claimed gain needs examples beyond a developed fixture, a competitive control and a cost measurement.
4. Let the student learn from consequences that are independent of its own guess. Search can supply negatives. An imaginary goal never establishes a human preference. Compare rank and calibration on development, with and without personal evidence, against simpler rules. Check forgetting and preserve a safe rollback.
5. Freeze the next complete version before the new comparisons. Compare at the unchanged first-build budget on the prior suite. Label it a retest. Use new software histories and separate projects for unfamiliar work. Keep natural failures and count all technical exclusions.

## New cohorts and boundaries

Use the local historical snapshots only as inert data. No checkout, hooks, application imports or remote work. Start with up to 1,400 first-parent, single-line Python modifications per project, excluding tests, scripts, examples, documentation, formatting and docstring-only changes. Deduplicate identical functions. The revisions arrive from the existing bare repositories. The six training projects are Astropy, SymPy, Django, Matplotlib, Sphinx and scikit-learn. Development uses xarray and pylint. Reserve pytest, requests, Flask, seaborn and MicroPython. Earlier source-location experiments used different slices of those repositories. Distinguish an assisted known file, known line or examples from discovering them. Do not select easy failures as the denominator.

Keep the actual later source, compiler outcomes and maintained edits outside prediction. For edits with known context, compare exact output, syntax, applicability and abstention against unchanged and frequency baselines. Similar-looking code is insufficient to credit behavior. For preserved behavior, expose the source only to a declared observation interface or a separately labelled privileged parser. Hold independent inputs beyond the probe limit, and count unresolved behaviors. Compare passive, random, active, transferred and one-plan variants on identical opportunities. State precisely when generated inputs, a replay oracle, formal assumptions, authored primitives or a human direction were supplied.

No release thresholds change. A scoped prototype can earn a new capability while product qualification stays open.
