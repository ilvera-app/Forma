# Chapter 2 integration audit

13 December 2026 · [Open the evidence table](report.html) · [Original contract](../../chapters.md) · [Original scope](../README.md) · [Protocol](protocol.md)

**Decision. Keep Chapter 2 open for one transfer test.** The controlled demonstration now connects a request to a reversible edit, real responses and a replayable Chapter 1 history. The original scope explicitly keeps the real-project gate open when the project lacks a native receipt. Flaskr has no such feature. The experiment adds one and supplies its interpretation. Repeating the same cases cannot resolve that limitation.

[Later transfer test](../transfer/README.md) used native Django-reversion records with an assisted driver.

## What we found and changed

The earlier [project runner](../project/run.py) used a small graph for a conflict prediction. Its [receipt audit](../project/audit.py) built another graph and changed recorded queries after execution. They established separate behaviors. The new [driver](route.py) carries one World through 33 events. Its ticket gates a four-file change in a temporary copy. A response adapter uses that same graph to decide what the HTTP client receives. The driver modifies the actual receipt reader in isolated copies to remove scope, use the wrong account, or return a claim without consulting storage.

The original user instruction is preserved in [the handoff](handoff.json). The supplied interpretation of “tackle that gap” is to prevent stale writes and verify the particular save after a lost reply. The earlier GPU request is separately recorded in [Chapter 10](../../scale.md). The mapping to this task, the patch, expected revision, trust checks, account, owner sessions, two-account collision and test cases are researcher-supplied. The experiment does not demonstrate independent language understanding or patch generation.

## Acceptance review

| Requirement | Finding | Evidence |
|---|---|---|
| Pinned project, request, goal and accountable observations | Demonstrated on the supplied route. SQL, request, file hashes, function lines and responses link back to the history. | [Handoff](handoff.json) |
| Native project write, receipt and visible status | Open. The original project supplies a write and UI. The proposed patch adds the receipt and the harness adds the last response check. | [Diff](edit.diff) |
| Imagination and action separation | Branch predicted a confirmed save and could not issue a ticket. Stale source ticket rejected, peer edit preserved. | [Branch](imagination.json) |
| Correctly scoped confirmation | All five supported checks passed. All six negative checks withheld. A revision-only check falsely confirmed four cases and a filter-presence check two. | [Run](route.txt) |
| Stale submissions and later edits | HTTP 409 preserved revision 7. After a peer saved revision 8, the original save remained historically valid. Loss of account evidence withdrew the confirmation. | [Responses](report.html) |
| Compatibility | Original 24 passed. Patched app with original requests passed 23 and failed test_update. After migrating the request in that test all 24 passed. Legacy clients need revision and submission fields. | [Baseline](baseline.txt) · [Failure](compatibility.txt) · [Revised](revised.txt) |
| Rollback and restart | Discarded interrupted and completed copies. Verified 22 original files. Fresh process replayed all 33 events. Final state had no active ticket. | [History](history.json) |
| Preserve Chapter 1 behavior | Reran 1.6 million reference value and read-set checks plus fork, revision, contention and transition tests. | [Results](core-checks.txt) |
| Independent transfer | Open. All cases are visible development cases. Five positives include repeated restoration checks. There is no external performance estimate. | [Protocol](protocol.md) |

The clean and faulty readers could both return “Saved revision 7”. The guarded client instead received “Save unconfirmed” when the bound account was wrong. This used a strict expected SQL statement plus a direct row check. A harmless query rewrite can therefore be refused. The two reads share one database and this demonstration is serialized. It cannot guarantee a consistent cross-process snapshot. The source comparison before copying is also separate from the atomic Git publication prototype.

## What remains separate

| Earlier work reviewed from saved outputs | Link to this run |
|---|---|
| [Anonymous discovery](../discovery/README.md) and [cross-layer observations](../project/links/README.md) | No automatic solver supplied this route's account mapping. |
| [Learned attention](../project/continuity/README.md) and [diagnostics](../project/field/challenge/README.md) | Neither decides which observations the new graph receives. They remain advisory experiments. |
| [Recorder and restarts](../project/field/README.md) and [locked verifier](../project/field/challenge/locked.py) | Separate databases and receipt formats. This run uses its own Flaskr receipt and a discarded response. |
| [Conditional action](../project/field/action/README.md) and [dependency capture](../project/field/perception/README.md) | Separate protections for Git, versioned rows and staged previews. The combined demonstration uses the earlier patch's conditional row update. |
| [100 Flask revisions](../project/field/history.txt) | A memory experiment on a separate history. Reloading one World here does not show automatic rebinding after a project change. |

## Reproduce and hand off

From this directory run python -B route.py and python -B report.py in the [field environment](../project/field/README.md). Run python -B ../../foundation/checks.py with psutil in the workspace environment. The integrated application run took 17.84 seconds before the reload, and the foundation checks took 28.73 seconds. The driver creates new submission and event IDs. Save reports before repeating. A fresh process verifies the on-disk byte digests, including the Windows line endings. Matching digests permit integrity checks against these saved artifacts. They do not protect a malicious rewrite of all copies.

Chapter 3 can consume the request, interpretation, source manifest, candidate, branch, evidence, receipt identity, dependent permissions and retractions in handoff.json and history.json. Unknowns include whether the user would prefer to merge two valid drafts, the correct authority for third-party receipts and which links survive code changes. No merge was selected on the user's behalf.

**Stop rule.** Freeze this route as a regression. Next choose a different existing project with a native durable receipt, a real request and a visible readback. Freeze the held-out faults before adapting the interface. Require the same history to drive the response and reload with no stale permissions, no false confirmations, every supported positive confirmed and a byte-identical original after rollback. Report every supplied mapping. Independent two-cohort qualification of the complete architecture stays in Chapter 9.
