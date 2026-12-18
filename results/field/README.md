# Can persistent reasoning repair unfamiliar software without a working reference?

**Decision. The end-to-end gate remains open.** Across 181 historical reports in 14 repositories, the learner reproduced 12 observed changes and proposed five edits. Two matched the developer revision on the reported input. Neither survived the stronger evaluation. No edit was applied to an upstream checkout or promoted into the editor.

The [previous decoder experiment](../bridge/README.md) had a trusted source of correct answers. Here the predictor had issue text, the parent project's source, its existing tests, and its own experiments. It could observe defects in the parent and test a provisional patch. It could not query the developer's fixed behavior. The owner compared later revisions only after the proposal ledger was locked.

## The release gate

| Stage | All | First 30 for calibration | Later 151 |
|---|---:|---:|---:|
| Reports included | 181 | 30 | 151 |
| Produced a testable interpretation | 64 | 13 | 51 |
| Ran project code | 41 | 8 | 33 |
| Candidate failure | 22 | 3 | 19 |
| Selected reproducible probe on parent | 21 | 3 | 18 |
| Matched the historical behavior change | 12 | 2 | 10 |
| Proposed edit with online memory | 5 | 0 | 5 |
| Matched the later result on that probe | 2 | 0 | 2 |
| Independently supported repair | 0 | 0 | 0 |

A reproduction requires a failing parent observation and a passing later observation twice, both touching changed code. Five of the twelve reproductions had a specific positive condition. Six used reported exceptions and one inferred that a call should finish. A crash disappearing is weak evidence of intent. This was issue-guided reproduction, not independent discovery of twelve bugs from scratch.

A strict repair also needs the same output as the developer change, preservation of comparable controls and at least one separately extracted new developer assertion that fails before and passes after. All such identified assertions must pass. The grader can only translate a subset of tests. Missing independent assertions block acceptance. It did not run full upstream suites.

| Later cases | Proposed | Same result on the selected input | Strict repairs |
|---|---:|---:|---:|
| Fresh memory per issue | 4 | 1 | 0 |
| Frozen after 30 reports | 5 | 2 | 0 |
| Continuous updates | 5 | 2 | 0 |

Online memory changed the search trace on all 21 cases with probes. It did not beat frozen memory. The learner tried 996 candidate edits across the 21 searches. It updated its prior from local checks, including guesses about whether a call should finish. This rewards some wrong changes. The learner has no automatic access to the later grading outcomes.

[Issue ledger and scores](scores.json) · [Frozen predictions](lock.json) · [Protocol](protocol.json) · [Input inventory](data.json) · [Additional challenges](stress.json)

## Why the apparent successes failed

In [pydash issue 349](https://github.com/dgilland/pydash/issues/349), the original call to prune the text “v1 beta” at length two produced “v...”. Forma's edit produced the desired “v1...”. The edit exchanged two branches. On 59 additional comparable inputs, it matched 43 of the 44 changed behaviors and broke six of the 15 unchanged ones. The old code and the [later revision](https://github.com/dgilland/pydash/commit/d81e4dfcdf80c650997cec7c9d713717a2a6104f) agreed on those six. One successful example hid the loss of an existing requirement.

For python-stdnum issue 188, the candidate used a substring's length in place of its content. It matched only 21 of 27 independently changed neighboring behaviors. The other three proposals failed the original comparison. The additional inputs were generated mechanically from the probe after the primary lock. They are diagnostic, not new blind trials.

## What was implemented

[ProjectMind](../../discovery/project_mind.py) and the [persistent entry point](../../discovery/persistent.py) expose a common state and different reasoning procedures. Evidence format determines the starting procedure. The choice of procedure is still programmed. The issue benchmark used the report path, and the example benchmark carried forward its edit statistics. The combined local interface was assembled around these components and smoke tested separately. The previous temporal and structural learner is available for resettable probe tasks. It was not the mechanism editing these repositories.

| Requirement | Implemented | Remaining gap |
|---|---|---|
| Identify the environment | Detect available issue, example or observation evidence | No learned discovery of arbitrary interfaces |
| Discover missing evidence | Trace failed calls and check nearby inputs, compare rival explanations in example mode | Little coverage of prose-only reports |
| Competing explanations | Test alternate interpretations and candidate changes | A passing weak interpretation can still win |
| Adapt representation | Mine expression contexts, compose programs, search sparse conditions | Hypothesis languages are supplied |
| Retain procedures | Persist operator statistics, abstract expressions and challenged programs | No demonstrated improvement over frozen memory |
| Infer desired outcomes | Use issue expectations, assertions, local invariants and visible examples | No dependable independent specification of what ought to happen |
| Apply to projects | Run actual parent code in WASI and propose localized edits | No validated end-to-end repair |

## Separate specification-only test

The owner extracted groups of human-authored assertions and examples. The learner saw literal input-output pairs only, without names, source implementations or hidden pairs. It searched short expression programs and tested promising procedures against an extra visible example. It retained a procedure only when that internal challenge succeeded. Exact means the inferred program matched all withheld pairs in the group. These are extracted examples, not full implementations or verified complete contracts.

The first 70 groups were calibration. Of nine additional successfully acquired repositories, four had eligible groups. The other five contributed none. The 12 new groups contained 42 withheld pairs. Online, frozen and cold learners each proposed three programs, solved two complete groups and recovered nine pairs. Nearest example matched 13 pairs but solved only one whole group. The two complete groups came from one file. Their shared rule depended on the largest character in a string representation. This is a shortcut with no demonstrated general validity.

A later ambiguity check found alternative programs agreeing with visible examples and disagreeing on a new input for nine of 19 proposed groups across both splits. This check is exploratory and does not change benchmark outcomes. The live entry point now exposes such a disagreement when found. Failure to find a rival is no proof.

[Specification scores](../specification/results.json) · [Protocol](../specification/protocol.json) · [Rival hypotheses](../specification/ambiguity-typed.json)

## Independence and limitations

- These are local internal trials on public repositories newly acquired for this run. They are not an externally administered blind benchmark. Prior Forma work informed the interpreter, issue reader and hypothesis vocabulary.
- We selected linked issue and revision pairs with a Python runtime change. A commit mentioning an issue is imperfect evidence of a complete fix. Pull requests, closed reports with no eligible linked change, inaccessible sources and unsupported categories never entered that population. All 181 selected cases were retained. One project accounts for 76.
- The owner passed parent files and issue text to the predictor. GitHub reported activity after the linked commit on 179 issues. That can include closure or comments. We did not recover original edit histories, so the text is not guaranteed contemporaneous. Explicit patch language was screened, but hints can remain.
- The local predictor and evaluator have procedural separation and separate input files, not a remote access boundary. The owner stored later commit IDs separately. The benchmark code was developed with aggregate parser diagnostics, a few early issue titles and pre-change failure metadata visible. The prototype was frozen before grading. Developer outputs, hidden assertions and grades were not learning signals.
- Unsupported setups and missing imports remain common. The read-only WASI guest includes selected Python dependencies. Earlier project data and untrusted package source are not imported as host libraries. Repositories were cloned bare. No network calls from project code were needed.

## Local use

From Forma, **python -B -m discovery.persistent --project PATH --issue ISSUE.txt** inspects a Python checkout and a local issue file. **python -B -m discovery.persistent --examples CASES.json** takes at least three JSON pairs of input argument arrays and expected values. The controller stores local observations and proposals under state/field/live. It begins with the sealed checkpoint from 181 reports and 82 groups. It records unresolved tasks and treats any patch as an unverified hypothesis. It never writes to the subject checkout. The measured trials used separate prequential checkpoints. Replaying a task with the final checkpoint is not a new held-out result.

Use **python -B -m discovery.check_field** to audit all historical search orders, memory transitions and restart behavior. **python -B -m discovery.field_grade** and **python -B -m discovery.spec_trial grade** grade the sealed predictions. They require the local data caches.

## Next decision

Prioritize learning what must stay unchanged. Require a candidate to account for a failing case and a contrasting nearby case before promotion. Reject a proposal when multiple plausible rules fit the visible behavior and disagree outside it. A useful next test would reserve entire new repositories and require a verified localized fix, preserved controls and an advantage over frozen memory at equal execution budget. Do not spend a long training run on the present local reward.
