# Transfer audit · Django-reversion

13 December 2026 · [Interactive role tests](report.html) · [Frozen protocol](protocol.md) · [Case plan](cases.md) · [Previous audit](../audit/README.md)

**Decision. The native receipt experiment succeeded with assistance. Autonomous transfer remains open.** The previous runner stopped at its Flask revision pin. Removing the pin would still leave Flask-specific file names, HTTP routes, SQL and patch logic. It would be misleading to report these results as a second project solved by the unchanged system.

## What was supplied and what was discovered

| Source | Contribution |
|---|---|
| Project | [Django-reversion 6.0.0](https://github.com/etianen/django-reversion/tree/206ba33f0132bd6810b5ebc2468c23545ddd9f66) supplies the revision, version, user association and serialized object. The library and its test models were unchanged. |
| Researcher | Selected the package, supplied a Django writer, mapped the draft task to one text field, treated the revision comment as a request marker, selected five inputs, provided six controlled saves, current-value conflict check, rollback, native grading query and expected decision semantics. No new receipt table was added. |
| New generic mechanism | [Observer](observer.py) written and hashed before checkout inspection. It enumerates SQLite tables with a single primary key, flattens JSON, follows declared single-column foreign keys one step and replaces paths with opaque hashes. It assumes exact string equality and a unique historical row. Schema links come from SQLite. |
| Discovered | [Six surviving paths](mapping.json) for the five shuffled controls, including two paths for the object number. The model found the acting user and comment through a different table, and the saved value and object type inside a serialized field. No field names or outcome labels entered the fitting function. |
| Existing Forma | Chapter 1 World retained the user request, commit, predictions and observation digests. The same record supplied the displayed candidate or unresolved response and reloaded in a new process. Predictions have no authority to authorize a write. The existing Flask driver made no edit. |

The generic mechanism is constrained matching by intervention. Each calibration save changes one input from a common baseline. Candidate locations must reproduce the input on every calibration example. The exact columns were never passed to the matcher. Information about which inputs deserve attention was supplied. Rollback uses disposal of a copy and database. The result is a historical readback, not a feature patch written by Forma.

## Evidence

[Baseline refusal](baseline.txt) · [21 selected upstream tests](tests.txt) · [Predictions](predictions.json) · [Native grades](grade.json) · [Scoring](scores.txt)

12 batches of 14 checks on new user and object IDs produced 36 eligible confirmations and 132 cases to withhold. These are repeated checks on one development project. The complete engine was not trained on this project. The new mapper calibrated on its six supplied writes. Native labels were computed after each response and excluded from fitting. The driver and grader share a process and the same storage. There is no independent external qualification.

| Method | Matching records found | False matches |
|---|---:|---:|
| Always abstain | 0 / 36 | 0 / 132 |
| Values anywhere | 36 / 36 | 108 / 132 |
| Values together in any linked row | 36 / 36 | 12 / 132 |
| Same row plus uniqueness, added after initial scoring | 36 / 36 | 0 / 132 |
| Frozen matcher without schema links | 0 / 36 | 0 / 132 |
| Frozen matcher | 36 / 36 | 0 / 132 |

The [stronger comparison](control.txt) reproduced all grades and predictions. It tied on the original cases. The new matcher therefore earned no advantage claim from those cases. [Supplementary tests](follow.md) deliberately put every correct value into the wrong roles. With only the swapped record, uniqueness accepted a wrong result. With the genuine record added it abstained. The matcher distinguished all 96 probes. [Role results](roles.txt) · [Case data](role-tests.json). These are targeted counterexamples chosen after seeing the tie.

## Limits that matter

* Adding an irrelevant sixth input to calibration produced zero locations for that control and forced abstention on every request under the frozen rule. Without independent input variation the fitting precondition failed. The system still depends on good input selection.
* Repeating the lookup without executing a new request produced exactly the previous evidence. The claim is limited to one matching historical record. The comment is ordinary text with no guaranteed uniqueness or transaction identity.
* The matcher cannot choose its own interaction channels, learn arbitrary transformations, or discover unconstrained relationships. The helper supplies nested decoding, joins, sampling and the conflict check. A current-value guard cannot detect a change that was reversed before the check.
* The change was made to application data through the library, not the library source. This does not repeat the entire Chapter 2 request-to-code-edit path. No approval was issued. Withholding stale approvals is therefore untested by this transfer. The earlier conditional execution and authority tests remain separate.

All 114 original files retained their hashes. A separate process replayed 173 events, including four stress probes and retirement of the active prediction. Reload verifies recorded results and support digests. It cannot reconstruct the discarded database from hashes alone. The transfer run took about eight seconds on this machine, excluding installation, tests and other comparisons.

[Completed input-selection test and stopping decision](selection/README.md)

## Original decision and next test

Keep Chapter 2 open for one focused question. Can Forma select the relevant inputs itself, while distinguishing information needed for identity from incidental information that happens to vary? Present redundant inputs, irrelevant controls and correlated impostors in a randomized order. Require it to propose and perform disambiguating interventions before accepting a role. Include an intentionally indistinguishable pair and count abstentions. Compare against hand-selected inputs and a direct schema baseline. Do not silently drop fields that fail to map. A missing required field must block the claim.

## Reproduction

Use Python 3.12 with [the pinned dependencies](requirements.txt) and the tag above checked out under upstream with Git line ending conversion disabled. Run baseline.py, harness.py, transfer.py, score.py, control.py, roles.py and report.py with python -B from this folder. [Driver](transfer.py) · [Training observations](training.json) · [Candidate history](history.json) · [Source hashes](manifest.json). Running the transfer overwrites its experiment outputs with fresh event identities. Saved text files capture the original runs.
