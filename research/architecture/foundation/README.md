# Chapter 1 · A working foundation for shared decisions

**Result · The five stages pass within the prototype scope.**  
[Open the results dashboard](report.html) · [Acceptance protocol](protocol.md) · [Mathematical design](semantics.md) · [Chapter contracts](../chapters.md)

One runtime represents observations, uncertain alternatives, changing goals, a learned view, different decisions and a separate eligibility check. It can revisit an old state, test an imagined change and withdraw support for a decision. A concept wakes when something it actually reads changes. A change of evidence can invalidate a commitment even if the answer looks identical.

This is a functioning substrate for further engineering. It has a fixed graph, supplied operations and trusted observations. It cannot yet read an arbitrary project, learn taste, invent arbitrary new operations or work independently as an engineer. The broader [Checkpoint 10](../../checkpoint-10/README.md) remains open.

## Acceptance record

| Stage | Delivered | Check |
|---|---|---|
| 1 · Define the substance | [Semantics](semantics.md) specifies thoughts, concepts, identity, uncertainty, roles, active reads and validity. | Every implemented operation has a restricted interpretation. Skipping unaffected values requires pure operations and complete read tracking. |
| 2 · Implement storage | [Core](core.py) stores a versioned graph, reverse links, immutable values, a journal and isolated forks. | [Checks](checks.txt) include 60 historical restores, collision rejection, stale reads and rollback after an invalid update. |
| 3 · Activate and communicate | Changes drive actual readers in dependency order. A subscriber can revise a proposal or ask for an investigation through its output. | On every randomized step, four strategies matched the independent reference. The suite also checked reverse links and support changes with identical values. |
| 4 · Integrate | [One execution](integration.py) reuses the earlier [save simulator](../../checkpoint-10/shared/world.py), [changed retry logic](../../checkpoint-10/shared/world_v2.py) and [learner](../../checkpoint-10/shared/learn.py). One learned distribution feeds an action suggestion and a risk to investigate. | [History](walk.json) shows an isolated simulation, goal change, corrected evidence, an independent preference, and removal and restoration of a learned representation. [Independent audit](audit.txt) checks 3,600 histories and both downstream decisions. |
| 5 · Stress and verify | [Correctness suite](checks.py), [four-engine benchmark](stress.py), [journal and forecast audit](audit.py) | Passed the written correctness gates. The local speed gate passed. Dense updates lost. Fixed two-field prediction tied the learned view. |

## The most important correctness result

We deliberately gave two histories the same first proposed write and different receipts as their second write. An early version used the first proposal as the entire revision identity. A ticket from the wrong history was then accepted. The initial test suite missed it. [Earlier implementation](before-fix/core.py) is preserved solely as failure evidence. The current version identifies the complete ordered batch under the snapshot. The same-first-write regression, original checks, stress test, save run and audit were repeated after correction.

[Final checks](checks.txt) covered 10,000 seeded batches across 20 graphs of 160 nodes. An independently written, full evaluator calculated the values and exact direct read sets for each update. This yielded 1.6 million checked node states, with no discrepancy. The reference covers the generated Boolean, unknown, selection and gate operations. It is not a second implementation of every possible operator. Another run checked all 26,244 ordered transitions among 162 small states. In 1,000 two-writer rounds one proposal committed and one became stale each time. In 1,000 forks the parent history was unchanged. These are engineering tests, not a proof of absence of bugs.

## Cost under stress

[Final timing output](stress.txt) · [Individual measurements](stress.json). Each graph has 100,000 nodes. Median milliseconds per committed change including a proposal and journal entry, excluding setup and comparison. Static and active both stop when a value is unchanged.

| Workload | Changes | Full rebuild | All potential dependents | Static + cutoff | Active + cutoff |
|---|---:|---:|---:|---:|---:|
| Local edits | 40 | 240.441 | 2.826 | 1.172 | **0.464** |
| Switch inputs, preserve values | 12 | 246.984 | 2.901 | **1.070** | 1.584 |
| Dense changes | 5 | **241.565** | 367.714 | 354.117 | 436.944 |
| 99,999-node dependency chain | 3 | **232.759** | 288.584 | 280.698 | 307.105 |
| One source, 99,999 readers | 3 | **236.846** | 358.149 | 359.534 | 368.568 |

The predeclared local comparison improved by 60.5% over static with cutoff. Local p95 fell from 2.440 to 0.736 ms. The active engine visited 80 nodes versus 440. The local graph deliberately places the changing input on the inactive side of nine out of ten selectors. This is a case where its index should help. It is not an estimate of average project speed. Local setup took 0.664 seconds active and 0.683 seconds static. Peak Python allocations during a separate build and local edit were 45.35 MiB active, 48.36 static and 33.33 full. These exclude input construction, interpreter overhead and native allocations.

Dense updates cost more because almost every value changed and the engine also managed links and scheduling. Use the full engine as a correctness reference and candidate for broad invalidations. No automatic switching policy was tested. Timings are one machine, fixed engine order and low CPU priority. Three- and five-change controls are useful counterexamples, not precise latency distributions.

## Does one learned concept transfer between decisions?

[Prediction output](integration.txt) · [Audit](audit.txt) · [Model](fitted.json). The same simulator supplied 1,800 earlier SQLite development histories. The tree minimized variance of joint physical outcome bits before receiving utility weights. Each test implementation ran the same 600 fresh schedules with three correlated futures, giving 1,800 DiskCache episodes and 172 unique observed snapshots per implementation. The two samples are paired. Observational features and actions are supplied. This is a controlled workload and a development check, not independent repository qualification.

| Mean squared probability loss | No observation | One field | Learned depth two | Best fixed pair from development |
|---|---:|---:|---:|---:|
| Original | .13561 | .11336 | .09926 | .09926 |
| Changed retry | .15215 | .13228 | .12214 | .12214 |

Both predeclared comparisons favored the learned view. Against one field the 95% resampling intervals for the difference were −.01816 to −.01009 and −.01385 to −.00651. Resampling kept each triple together. The stronger fixed-pair check was added after the main run. It selected current author and dispatch, matching every prediction. Keep the simpler version as a baseline for Chapter 2.

On the original system, replacing constant memory with the learned view changed 1,515 action proposals and 654 investigation priorities. Mean supplied action reward rose from 2.122 to 2.326. The frequency of the risk picked for inspection rose from .652 to .863. This tests risk ranking, not whether an investigation resolved the problem. Both gains were positive against the one-field control in the paired audit. The changed version produced 530 previously unseen outcome rows. Absolute prediction error increased. Both decision scores stayed unchanged under these objectives, so do not claim that the system adapted to that change.

The [walkthrough](walk.json) deliberately selects an example where a changed goal changes the ranked action. The ranker answers the original timeout question using the original sensor fields. After later evidence arrives its output remains a historical scenario suggestion, never a live instruction to retry. The account scope, receipt and preference updates in this example are scripted. The only gate here tests support for a receipt, not permission to write or proof that the revision is latest. No production data was modified.

## Run or inspect

On this Windows workspace, run the following in this directory with Python 3, NumPy, psutil and the workspace DiskCache source. The experiments use one low-priority process at a time. The scripts rebuild the result files, so retain a copy when comparing machines.

    python -B checks.py
    python -B stress.py
    python -B integration.py
    python -B audit.py
    python -B report.py

The [protocol digest](protocol.sha256) identifies the pre-measurement document. The [saved live history](history.json) can be reopened with World.load. The report generator replays every live walkthrough state. The original measurements remain in before-fix for comparison. Gate changes require a new protocol version.

**Handoff.** Chapter 2 must supply real observation sources and revision boundaries, create role bindings from project evidence, and separate a suggested change from authority to act. Preserve this suite as a regression test. The scope of active concepts here is conditional activation and propagation. Whether they can independently discover missing connections remains open.
