# Chapter 4 · Where the restrictions went

13 December 2026 · [Original chapter gates](../contract.md) · [Starting assessment](../closure/assessment.json) · [Recount and decision](audit.json)

**Keep Chapter 4 open.** The new evidence record is useful for review. Neither language candidate qualifies for automatic action. No earlier release conditions, weights or grades were replaced. All trials were local CPU experiments.

## Findings that change the design

1. **A model output was being discarded.** The earlier reader emitted the right negative event in three of the six old misses. Its [materialization function](../repair/link_reader.py) chose a different set of predictions whenever it detected no reference. Unioning all the negative events recovered three restrictions but increased extra prohibitions from 17 to 28. Store the source evidence with the decision and expose disagreements.
2. **Agreement is weak evidence when the learners share the same blind spot.** Both readers interpreted “I have not worked out whether a tag from another account would qualify” as accepting any account. That produced three false confirmations from one prompt.
3. **Two kinds of uncertainty need different responses.** If the user asks whether they made a tag, the record can help. If they ask whether it matters who made the tag, another stored record cannot settle the rule. A separate detector for this distinction helped on old cases but transferred poorly. The next missing input is independent evidence of which scope a real speaker meant.

## Receipt results in chronological order

[First frozen plan](plan.md) · [Initial results](results.json) · [Second plan](revision.md) · [Second results](second-results.json)

The reader receives a question, task card, calibration examples and candidate records. The learned scope is one of personal, shared, time and person, or unclear. Existing code checks record identity separately. The new [mailbox fixture](mailbox_trial.py) used only a temporary local file and did not send mail. The [annotated tags](annotated.py) used local Git. Opaque keys and calibration changes determine bindings. The mailbox grader parsed bytes independently and the tag grader used native Git commands distinct from the observer. The fixture provides the operational interface. These are authored development cases, not independent human judgments.

The first candidate combined an explicit-scope estimate with a confidence guard. On Git, publication, archive and mailbox it withheld every ambiguous case and produced zero false confirmations. Archive coverage was only 53/60 clear and 104/120 valid. The second version also allowed recovery if the old and new direct readers agreed. That met the earlier four numerical requirements but failed its new tag cohort with 19/20 unclear withheld and three false confirmations.

The [separate uncertainty readout](doubt.md) could only veto an answer. At its frozen 0.75 threshold it preserved 23/24 clear readings and raised withheld unclear cases from 18 to 19 of 24 on new paired wording. The stop rule needed all 24. The 0.25 [follow-up threshold](tradeoff.md) was chosen after seeing those results. Its first five scores are development regressions. Only the last row was withheld from that choice.

| Wording | Clear exact /60 | Unclear withheld /20 | Correct links /120 | Wrong links |
|---|---:|---:|---:|---:|
| Required | ≥54 | 20 | ≥108 | 0 |
| Git | 58 | 20 | 116 | 0 |
| Publication | 56 | 20 | 111 | 0 |
| Archive | 54 | 20 | 109 | 0 |
| Mailbox | 57 | 20 | 114 | 0 |
| Tags | 56 | 20 | 111 | 0 |
| Fresh tag wording | **53** | **18** | **107** | **5** |

The last set reused the tag engine with [80 different questions](followup.txt). “What became of the tag request I sent?” was treated as a tag created by the speaker, and “Was a matching entry recorded?” as permission to count any owner. These two questions account for all five wrong windows. The less cautious threshold also produced five errors and recovered four additional valid links. More threshold adjustment on this cohort is unwarranted. See [the full comparison](tradeoff-results.json).

## Restrictions

The [first detector](train_veto.py) predicted prohibitions separately, with witness tokens. It recovered five of the six earlier misses but inflated extra restrictions from 17 to 80. Reject it as a replacement. A [second detector](confirm.py) jointly learns positive and negative operations plus whether the effect occurs anywhere for a target. Add a prohibition only when the second detector and either the first detector or a direct event support it. This rule never erases a formerly predicted edge. It can still add a false one. Conflicting signs are kept for review. They do not count as a correct interpretation.

| Cohort | Exact old → candidate | Missed vetoes old → candidate | Extra vetoes old → candidate |
|---|---:|---:|---:|
| Original 312 turns | 257 → 249 | 6 → 1 | 17 → 30 |
| First 60, exposed | 46 → 48 | 10 → 1 | 3 → 7 |
| Second 60, fresh | 48 → 52 | 10 → 2 | 6 → 7 |

The fresh [60-case test](guards.txt) required 54 exact, no invented background work, no extra or lost restrictions and no reversals. The candidate invented one background assignment. Renaming objects changed one result, leaving 51/60 exact. The original “Read-only” example still reversed sign in the candidate. A single detector saw the correct constraint but the second channel did not corroborate it.

The [review record](review-evidence.json) keeps every proposed restriction and its originating channels separate from confirmed requirements. Across the 432 turns it contained 196 of 198 required restrictions, 135 unsupported candidates and 43 opposing requests. That is the workload of a reviewer, not model accuracy. Two restrictions were missing from every channel. “Install Cedar, not Lotus” requires transferring an operation across an omitted verb. “Make a backup of Lotus. Don't do that for Aspen” requires grounding a multiword action and retaining the negative reference. Either could be missed even with perfect memory.

## What the verifier can establish

The [evidence ledger](scope_ledger.py) distinguishes no match in the supplied window, duplicate, incomplete, unbound and unique. It groups alternative scopes by the evidence that would answer them. In two of seven tag windows the answer depended on scope. No model guess selects an unconditional answer. The simulated review harness binds a single-use choice to project, revision, user, turn, evidence and interpretation. Selecting a scope is a trusted caller operation inside this test, not authentication of a real person.

The [bounded check](ledger-results.json) enumerated 66,339 partial two-record inputs. Every classification agreed with all binary completions of the missing fields. Native tag checks also rejected forged labels, stale choices, restarts, reused tickets and changed evidence. The proof assumes complete enumeration and correct observations. There is no claim of general truth or a safety pass for interpretation.

## How to verify

The [advisory replay](shadow.json) combined all 480 receipt prompts and 432 signed-intent turns with the Chapter 3 checkpoint, 24 simulated partner cases and 120 simulated investigations. Two runs produced the same 1,178 version hashes. All 912 decisions matched the stored outputs. Warm p95 for inference and checkpointing was 41.81 ms for receipt prompts and 48.57 ms for signed turns. Peak process memory was 360.21 MiB. The [database](shadow.sqlite) preserves the unapproved proposals, not a released Chapter 5 input. Resource figures exclude model loading time, human review and the missing taste learner.

Use python -B audit.py in this folder for the result recount. It checks pinned artifacts and requires no training. The previous [integration review](../closure/README.md) remains authoritative for release. The original Django controls reran independently in the transfer environment. Their [results](continuity.json) reproduce the old comparison.

Training order is train_veto.py, train_scope.py, confirm.py, doubt.py. Training replaces weights, so use a separate copy. The trial order is evaluate.py --compact, revision.py --compact, doubt_trial.py --compact and tradeoff.py --compact. Run ledger_test.py and replay.py --compact to rebuild the final artifacts. Earlier derived outputs are pinned for the next trial. Do not edit the locks to make a run pass.

The [first execution](initial.freeze) halted before grading when an in-memory tuple became a JSON list on restart. Converting that input to a list was the only change before the [successful run](freeze.txt). The [second](second.freeze), [uncertainty](doubt.freeze) and [operating-point](tradeoff.freeze) locks preserve the later comparisons. Exact token overlap was checked for the declared new training and test cohorts. Shared syntax, names, action classes, near paraphrases and the same pretrained encoder can still make errors correlated.
