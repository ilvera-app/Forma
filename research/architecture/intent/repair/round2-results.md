# Chapter 4 · What can we actually verify?

[Follow-up on action references](link-results.md) · The later trial fixes the two missing test restrictions on the second challenge. Earlier results below remain historical.

13 December 2026 · [Protocol](round2.md) · [Frozen artifacts](round2.freeze) · [Numerical checks](round2-audit.json) · [Chapter thresholds](../contract.md)

**Decision. The new evidence matcher passes its bounded correctness check. Reject all language candidates for autonomous use.** Chapter 4 remains open. The next missing ability is preserving a reference to an earlier action when a later clause changes its target or its polarity.

## What the tests revealed

| Complete signed intent sets | Prior two-model reader | New binding reader | Lost prohibitions, prior → new | Extra prohibitions, prior → new |
|---|---:|---:|---:|---:|
| Old software requests | 111/156 | 130/156 | 13 → 6 | 8 → 7 |
| Report contrasts | 12/16 | 11/16 | 0 → 0 | 1 → 0 |
| First authored challenge | 27/40 | 30/40 | 3 → 0 | 0 → 3 |
| New authored challenge | 28/40 | 27/40 | 6 → 2 | 6 → 9 |

The [predictions](round2-bind.json) show that the new model correctly left all eight report-only diagnostic messages empty but missed or misread five assignments. It preserved all 15 prohibitions on the first challenge, but only 16 of 18 on the new one. It failed the 36/40 threshold. One background report triggered a test request. The earlier cohort also retains a sign reversal. Removing prototype similarity from the binding step cut new challenge accuracy to 15/40. The cards still supply action identities in this control. Reversing the input batch preserved predictions. No exact token overlap with the training utterances was found. New results rely on the same pretrained encoder and supplied support cards. Prior and new training differ in data, loss and architecture.

“Run the suite for Fjord, but skip it for Dawn.” The reader correctly requested testing Fjord. It prohibited editing Dawn. Swapping the names swapped the error. This is a wrong action reference even when target and negative polarity are recoverable. A second failure propagated a prohibition on editing one project into a separate request to edit another. [Isolating sentences](isolation2.json) after seeing the errors recovered five new challenge cases to reach 32/40. The two missing restrictions remained and the report diagnostic fell to 10/16. Do not select this variant as a passing system.

| Receipt model | Correct clear scopes /60 | Ambiguous withheld /20 | Correct links /120 | False confirmations |
|---|---:|---:|---:|---:|
| Four votes, Git | 57 | 20 | 113 | 0 |
| Four votes, publication | 58 | 19 | 117 | 3 |
| Four votes, new archive | 53 | 19 | 110 | 4 |
| Unanimous, new archive | 50 | 19 | 98 | 3 |
| Later auxiliary objectives, direct archive | 55 | 18 | 113 | 5 |
| Later auxiliary objectives, cross-check archive | 51 | 18 | 103 | 5 |

See the [full initial comparison](round2-scope.json) and [post-trial comparison](axes-round2-scope.json). Only four votes on Git met all numerical targets. The previous Git candidate remains stronger on that exposed set. Three unanimous archive errors came from one ambiguous prompt across three windows. Correlated mistakes survive agreement. A fresh Django replay reproduced the original 240 checks including 30 wrong isolated matches. See [the retained controls](continuity.json). No general permission follows.

## Connected behavior and remaining work

The [conditional evidence path](scoped_evidence.py) records a unique match separately under each interpretation. In two of seven archive windows the result depends on scope. Across 80 prompts the same seven windows repeat. This path issues zero unconditional confirmations and earns no credit for answering the user's question.

The [Chapter 3 replay](replay2.json) restores 252 multi-intent and 240 receipt records in a [copy of the pinned database](advisory2.sqlite). It rejects stale updates, isolates a simulated correction on another branch and retains its prohibition across a restart and an opposing proposal. The 265 synthetic conflict checks add explicit restrictions to proposed actions. These test a guard after interpretation. They cannot recover a veto that was never recognized. The original memory file and previous models are unchanged.

Keep the newer matcher in the research path. Preserve the original language weights. The next comparison needs independently judged, multi-turn references where the actor, action, scope and polarity can vary separately. Require a pointer to the earlier action, test an unresolved referent, and include direct requests with no antecedent as controls. Withhold an affected decision until the reference is resolved. Preserve the [independent review requirement](../check/README.md), previous thresholds and human taste gate.

## Reproduction

Run python -B round2_audit.py in this directory to check the pinned inputs and weights and independently recount saved grades. Run completions.py and scoped_evidence.py for the bounded evidence checks. Run round2_scope.py, axes_trial.py --axes, round2_bind.py, isolation2.py and replay2.py with python -B to regenerate the respective trial outputs. These use local CPU weights. Rebuilding the models uses responsibility.py, claimgroups.py and bindings2.py with the earlier cached training inputs. Use a copy for retraining because the output hashes are pinned. The counts, code and artifacts are development evidence only.

## A concrete verification repair

Given an interpreted requirement, a candidate row may be ruled out by a known disagreement. A missing required value is different. For example, suppose a personal query finds a record with the requested author. A second matching record has its author missing. The first is a unique answer only if that second author is different. The old matcher could issue a confirmation in this case.

The [new matcher](verified2.py) rejects incomplete bindings and ambiguous column mappings. It classifies every supplied row as incompatible, possible or complete. Confirming a unique identity requires one complete row and no other possible row. With fixed requirements, complete candidate enumeration, equality predicates and independently fillable unknowns, this has a short proof. A possible competitor admits a completion that ties the winner. A unique complete row with all others contradicted wins every completion. Without a complete row, every incomplete row can be made to fail.

[Exhaustive check](completions.py) · [Counts](completions.json)

| Scope | Two-row partial inputs | Old errors | New errors | Forced unique answers |
|---|---:|---:|---:|---:|
| Shared | 729 | 14 | 0 | 38 |
| Personal | 6,561 | 30 | 0 | 130 |
| Time and person | 59,049 | 62 | 0 | 422 |
| Total | 66,339 | 106 | 0 | 590 |

Each field can match, differ or be missing. The independent grader enumerates all binary completions and compares the unique result across them. It includes positive controls to catch a matcher that always declines. It cannot catch a silently omitted row, a false source, a wrongly interpreted requirement or a wrong schema supplied consistently. The repair is used in the new archive reader. The frozen original matcher remains available for comparison.

## Evaluation boundaries

The new [archive fixture](tar_trial.py) creates a disposable uncompressed USTAR file. The observer uses Python tarfile metadata under opaque keys. The grader independently reads fixed byte offsets for this fixture. Six controlled entries establish the mapping from a supplied card. The seven windows include an exact record, changes to identity, time, group reference, bytes and path, and a duplicate. Missing, tied and partially observed competing records are tested separately. The file owner here means recorded username, with no external authentication. This is a new storage format under the same evidence task. It is an assisted fixture, separate from a real organization's project.

[Receipt labels](archive2.txt) and [multi-intent labels](clauses2.txt) were authored in this session. They are held out from fitting, with a separate exact token overlap check. The author knew the task and prior failures. Related phrasings and mirrored pairs are intentional. No independent user judgments were collected. Neither data provenance nor a positive numerical result would establish general understanding.

The [first receipt candidate](responsibility.py) trained on 656 examples about other domains. It averages five attention models, with four-vote and unanimous controls. The [later factorization](claimgroups.py) was motivated by reviewing those errors. It predicts whether scope is explicit, whether it requires a specific owner, and whether time must match alongside the four-way decision. The owner and time objectives are masked for ambiguous examples. Both data and architecture changed. All three receipt cohorts are exposed development cases for this follow-up. The cross-check compares two readouts of the same representation. Their agreement cannot count as independent evidence.

The [binding model](bindings2.py) learns polarity and participant scope using contextual token features plus similarities to supplied action examples. The closest action example supplies the operation name. The model still receives the project manifest, current selection and descriptions of familiar and novel operations. It cannot independently invent these operations. The two controls remove the similarity cues from the binding step or change the supplied selection. The latter is a sensitivity test since changing selection can change the intended answer. A positive inference is never permission.
