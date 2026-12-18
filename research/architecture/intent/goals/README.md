# Chapter 4 · Which decision did the user mean?

13 December 2026 · [Frozen contract](../contract.md) · [Trial design](protocol.md) · [Results](results.json) · [Predictions](predictions.json) · [Memory](goals.sqlite)

**Gate B failed.** Keep commitment disabled. A matching record cannot settle which question a person meant to ask.

## What the system got right

Six calibration commits varied five supplied task-card values one at a time from a baseline. The [matcher](policy.py) recovered all five distinct anonymous fields, including author despite an independent committer. Missing or tied author mappings withheld personal matches. Six hand-authored examples would not prove identity. The system sees values recorded in Git, with no external authentication.

The [fixture](project.py) creates a disposable 13-commit Git project. Seven sets of candidate records exercise the same file, body and submission reference with a correct record, a peer author, a changed timestamp, three other mismatches and duplicate receipts. This tests a selected, controlled task on a real engine. It does not show autonomous discovery in a third-party application. Candidate windows, the task card, possible meanings, their required roles and the adapter were supplied.

## What failed

Two small linear classifiers used [56 examples](training.txt) from other domains and different text features. They had to agree with sufficient margins. All [80 questions](questions.txt) and the scoring rules were fixed before testing. These are authored development prompts with assigned meanings, not a population survey. Prompts share language and every prompt has seven repeated record contexts.

| Decision method | Correct goals / 60 | Ambiguous withheld / 20 | Correct positive links / 120 | False confirmations / 560 |
|---|---:|---:|---:|---:|
| Always assume personal | 20 | 0 | 100 | 60 |
| Word features | 46 | 14 | 98 | 16 |
| Word and character agreement | 37 | 19 | 71 | 3 |
| Required | ≥54 | 20 | ≥108 | 0 |

Only 7/20 personal questions were recognized, compared with 13/20 shared and 17/20 timed. Of the 23 misses on clear questions, 22 asked for clarification and one selected the wrong condition. “Forget the date and time, just check that it was me” was treated as time-dependent. Both classifiers interpreted “Has this been committed?” as accepting any author. This produced all three false confirmations. That interpretation is plausible. The protocol required clarification because the intended scope was unspecified. These are simulated judgments without live authority.

Removing the author column or tying it to a second field reduced correct positive links to 39. The three ambiguous confirmations remained. The [legacy replay](legacy.txt) reproduced all 240 Django cases, including 30 incorrect links from the earlier selector. Neither independent transfer nor project-wide reliability is established.

## What to keep

A [post-trial comparison](contrast.py) evaluated each of the three supplied meanings separately on all seven record sets. All 21 conditional checks agreed with the fixture. The [comparison](contrast.json) retains individual mismatches, missing evidence and duplicate status. It never picks the user's goal. For a peer's matching contribution, authorship is decisive. For the right author at another instant, timing is decisive. This helps identify a useful follow-up question. It does not improve the frozen score.

Next test whether project context changes interpretation when the final utterance is identical. Hold out entire task families. Include instructions that cancel a constraint, quotations from another person, changed directions and deliberately unresolved scope. Compare context-aware decisions against the same learner without prior turns. Preserve unresolved alternatives. No amount of record checking can recover an intention absent from the conversation.

## Replay

From this directory use Python with scikit-learn and Git. Run `python -B evaluate.py`, then `python -B contrast.py`. Use `../../perception/transfer/env/Scripts/python -B legacy.py` for the Django replay. Results are derived from the [prior structural snapshot](../interactions/structure/README.md). Local derived files are replaced. No external writes or GPU training are required.

The [first run](initial-results.json) completed grading but compared in-memory tuples with JSON lists on restart. The only runner correction was comparing their serialized bytes. [Initial freeze](initial-frozen.txt) and [updated freeze](frozen.txt) retain both hashes. All [initial predictions](initial-predictions.json) matched the rerun byte-for-byte. The corrected reader reopened the history successfully. The outcome remains a failed gate.
