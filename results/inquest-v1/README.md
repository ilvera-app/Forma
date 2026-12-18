# Forma — learning from structure and challenging issue-only repairs

The fixed-input V1 incumbent remains in use. The new repair models are experimental. A score measures performance on its own task. Doubling a raw score above 50% is impossible, and multiplying a zero repair count gives no useful target. The working goals were 130 or fewer V1 errors and 18 verified repairs on the 72 original V2 issues. Neither has been demonstrated.

## General V1

[Locked results](scores.json) compare two models given 32 examples and eight choices. Neither can probe a simulator. The new model looks for joint signs of several effects that become predictable from products of input signs. These interactions were too unreliable. On the fixed panel the original made 261 errors, the candidate made 274. The candidate also increased constraint violations from 163 to 172. On a fresh draw they made 277 and 289 errors. Temporal choices on that draw were 41 and 39 correct of 256. **Reject the candidate.** The previous sensing experiment had an extra source of correct observations unavailable here.

## How much coding skill transferred?

The [role model](../../discovery/role_space.py) learns weights for recurring syntax paths, adjacent expressions and relationships between binding a variable and reading it. Each edit is represented by changes in these relationships plus the edit family and test coverage. Features are shared across identifier spellings. The vocabulary grows as patterns recur. The feature grammar, mutation operators and available tests are supplied by people. Forma learns which changes to prefer from their measured consequences. This is limited to ranking available edits.

[Paired comparisons](paired.json) use a 20,000-resample paired bootstrap across tasks. These panels have been reused during development. Their intervals measure task variability, with no adjustment for repeated experimentation.

| Panel | Previous | Learned with retention | Wins / losses vs previous | 95% difference in points |
|---|---:|---:|---:|---:|
| Generated MBPP faults, first choice | 55/180 | 77/180 | 25 / 3 | +6.7 to +17.8 |
| HumanEvalPack, strict | 52/164 | 56/164 | 8 / 4 | −1.8 to +6.7 |
| Additional HumanEval+ confirmation | 42/164 | 48/164 | 9 / 3 | −0.6 to +7.9 |

The strong result concerns generated faults. HumanEvalPack gives visible tests and at most 40 trials per problem. The [retained model](retained/human/scores.json) used 3,292 trials against 3,463 and had 12 first-trial strict successes against seven. The [additional checks](retained/human/external.json) reuse an archived input bank and apply only to strict successes. Three per arm were unavailable and receive no credit. The previous report recorded 43 confirmations with two unavailable. This replay recorded 42 with three unavailable. The two transfer intervals include zero.

[Unprotected learning](roles.json) and [protected learning](retained/roles.json) both reached 77 first choices. With protection the sequence was 68, 73, 73, 76, 76, 77 from 282 through 2,126 episodes. Only 1,497 final episodes had both passing and failing actions. More examples from previously seen training programs added little late in training. Vocabulary grew from 3,081 to 9,060 coordinates. [Protection](../../discovery/role_memory.py) projects the learned weights back toward feasible rankings and checks every former training win. It kept all prior training wins, reaching 1,350. Seven losses still occurred across consecutive updates on the 180 held-out tasks. This is offline consolidation with historical replay.

[Feature ablation](ablation.json) on the unprotected model cut first-choice wins from 77 to 57 when variable relationships were removed, 70 with coverage removed, 22 without structural evidence and eight with shuffled coefficients. This measures dependence on those features without refitting. [Timing](timing.json) covers all 180 panels under concurrent load. The old ranker took 2.33 s, the new cold cache 23.14 s and reuse 0.27 s. The [cache](../../discovery/role_session.py) reproduced every score exactly with changed traces and weights. Cold ranking remains expensive. The optional cache was timed separately from the benchmark.

## What counts as a repository fix?

The original 72 reports are development replays. The solver receives issue text and pre-change Python files, including existing tests. No developer patch or future tests enter prediction. Edits are executed in the existing read-only WASI guest. Predictions are sealed before grading. The original strict rule requires a repeatable failure that the developer revision resolves, a matching repair on a changed file, preservation of controls, agreement on variants and at least one separate new developer regression assertion. Each policy may try up to 96 edits. A direct match alone earns zero strict credit.

The [first experiment](v2-replay.json) reproduced two developer changes. The first passing proposal matched both directly. Active and random challenges each matched one. An inferred expected string came from a quoted method name. That mistake vetoed a valid proposal. The [11 additional cases](v2-fresh.json) gave zero verified fixes. These were previously unused reports with a commit reference within 48 hours of closure. The link can be weaker than an explicit fix reference.

The [coverage audit](coverage-replay.json) tried to find independent verification across every report without requiring a successful solver proposal. Thirty reports had extractable new assertions. Three produced any confirmed fail-to-pass witness in isolated batches. [Adding exception assertions and dependency support](expanded-replay.json) increased those counts to 32 and six. This diagnostic is sensitive to environment, batch ordering and incomplete extraction. It is not a mathematical upper bound. An unobservable issue stays in the denominator. The solver's low reproduction rate remains a separate blocker.

The [second policy](../../discovery/grounded_repair.py) retains locally supported assertions, tests comparisons between adjacent examples, reranks edits within functions using the unprotected role model and repeats the chosen result in a new guest. The environment also provides missing pure-Python dependencies and sibling project packages. Candidate synthesis, example interpretation, budgets and proof rules are engineered. Both active and random arms share the same survivors and check up to six neighbors sampled from the same pool. Active selection favors trace differences between edits. Parent outputs are observations of a possibly faulty program. A new exception can itself be intended. The optional [review API](../../discovery/review_repair.py) flags this boundary for inspection.

| Second policy | Total | Parsed | Ran | Possible failure | Confirmed reproduction | Active direct | Active strict |
|---|---:|---:|---:|---:|---:|---:|---:|
| [Original replay](context/v2-replay.json) | 72 | 41 | 30 | 15 | 4 | 2 | 0 |
| [Additional replay](context/v2-fresh.json) | 11 | 4 | 1 | 1 | 0 | 0 | 0 |
| [New reports](beyond/v2-new.json) | 96 | 48 | 20 | 9 | 0 | 0 | 0 |

First passing edits matched all four original direct outcomes. Both active and random checks rejected two. Neither showed a strict improvement. Only one reproduced report also had an extractable regression. On the new reports, all three arms proposed three changes and all three missed developer behavior. All three active proposals targeted completion alone. The extra search gave no reliable evidence of intent. This fails the transfer goal.

[New case manifest](../general-v2/beyond-cases.json) covers 12 previously represented repositories. The 96 issues differ from the 151 previous issues in ID, body plus title and parent revision. Prior fixed commits and the earlier growth harvest were excluded. Links use issue numbers in commit messages. No repair lookup, future test or external model was supplied to the solver. Public issue bodies can include hints, and 93 issue records had later updates. The original issue text at creation is unavailable. These are fresh reports within known repositories. The frozen policy ran first. Later diagnostic changes have no blind score.

## Two repairs after investigating failures

1. [more-itertools #1257](https://github.com/more-itertools/more-itertools/issues/1257) · [Patch](context/review-50.patch) · [Candidate comparison](context/paired-dev.json) · [Additional verification](context/paired-nonempty.json). The report printed two computations of the same quantity. Forma paired them. A numeric shortcut matched only 5/11 variations. After inspecting the public failure I added a transformation that separates missing data from legal input in tuple defaults and identity guards. It selected a private sentinel for one position, matching 11/11. On a separate sweep the patch and developer revision passed 101/101 groups containing 1,302 valid inputs and rejected all 60 invalid inputs. The parent passed 77 groups and rejected 32 invalid inputs. The [first sweep](context/paired-challenge.json) included four empty groups with zero calls. Removing them changed no executed input. The [end-to-end replay](context/live-replay.json) selected the same patch.
2. [python-benedict #683](https://github.com/fabiocaccamo/python-benedict/issues/683) · [Patch](context/shared-57.patch) · [Extra checks](context/shared-evidence.json). I added a search for one conversion used by multiple accessors and a guard that retains an already accepted key. A transcript assertion depended on an unsupported delete operation, so the new reader explicitly defers it. The proposal matched two supported expectations, six developer regressions and nine stable controls. The [integrated replay](context/live-shared.json) selected the same patch and flagged one deferred obligation. Deletion behavior and full upstream compatibility remain unverified.

Both transformations were designed after viewing development cases. These are engineering demonstrations. They do not establish independent invention or resolve the learning plateau. The [review-only interface](../../discovery/issue_partner.py) takes pre-change Python files and an issue string, defers crash-only goals and returns a proposed edit or abstention. It never writes the project. Its follow-up searches can exceed the official 96-edit budget.

## Reproduction from Forma

The original inquest grading module lacked an import for repository metadata. The scoring entry below adds the missing import, leaving sealed predictions and grading criteria intact. Grading repository trials executes the archived snapshots inside WASI. Reuse the local archives to avoid fetching live data again.

~~~powershell
python -B -m evaluation.inquest_general grade
python -B -m evaluation.inquest_scoring
python -B -m evaluation.grounded_grade
python -B -m evaluation.beyond_grade
python -B -m evaluation.inquest_coverage
python -B -m evaluation.extra_witness
python -B -m evaluation.role_trial grade
python -B -m evaluation.role_retention grade
python -B -m evaluation.role_transfer grade
python -B -m evaluation.retained_transfer grade
python -B -m evaluation.role_analysis
python -B -m evaluation.role_controls
python -B -m evaluation.paired_nonempty
python -B -m evaluation.shared_followup
python -B -m unittest discovery.test_inquest discovery.test_senses discovery.test_constrained discovery.test_growth discovery.test_delta discovery.test_joint discovery.test_process discovery.test_inductive discovery.test_partial_order
~~~

The next test should measure issue understanding before patch search. For every new issue, freeze an executable prediction of expected behavior, identify the public evidence for it, then grade separately against the parent and later revision. Keep a second, prequalified subset with independently runnable maintainer checks. Retain the full denominator for V2.
