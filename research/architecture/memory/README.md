# Chapter 3 · Project memory

**[Final quality review](finish-results.md) · Scoped prototype passed.** The two-request failure is repaired. [Acceptance plan](finish.md) · [Chapter 4 handoff](handoff.json) · [Replay](qualify.py)

13 December 2026 · Design proposal 0.1 · [Explore a real history](explore.html) · [Quality requirements](contract.md) · [Roadmap](../../12-architecture.md)

**What must Forma still know tomorrow, after the project changes and every running process stops?** It should remember the user's request, the reasons behind earlier decisions, which parts of the project those decisions depend on, and where the evidence is missing. It should open any exact detail without loading the entire project into active reasoning.

The first design choice is **one versioned history with several ways to read it**. Each region can build its own compact representation and work in parallel. They communicate by referring to the same observations, versions, claims and obligations. We can replace a learned representation without changing what happened.

[First working memory route](first-results.md) · One interrupted decision survived a process restart. The reader retained a missing requirement and kept project direction separate from personal style.

[Storage and recovery comparison](scale/README.md) · [Five layouts and three workloads](scale/report.html). The sparse-history prototype now has a bounded full-map cache, direct key retrieval and rebuildable checkpoints.

[Consequence tracking](consequences/README.md) · [Replay 24 edits](consequences/report.html). A dependency changed without changing the visible answer. The new dependency survived a restart.

[Cross-project recall](recall/README.md) · An invoice rule matched a telemetry stream until a longer input exposed a difference. The stored contradiction survived a restart.

## Start with the hardest failure

[Chapter 2](../perception/transfer/selection/README.md) lost the actor during calibration. Six wrong records looked sufficient across 30 checks. The model also learned to require an incidental timestamp simply because it was recorded.

For the question “Did my save succeed?”, keep these records distinct.

| Record | Example | On losing the account binding |
|---|---|---|
| Request | Preserve my draft without overwriting a peer | Retain the original words and the supplied interpretation |
| Required condition | This save must belong to the requester | Remains required |
| Candidate relationship | This account may be the requester | Mark unresolved and retain alternatives |
| Observation | A reader returned revision 7 | Retain the observation with its source |
| Commitment | Tell the user the save succeeded | Suspend and record the missing evidence |

The requirement comes from the goal. Losing evidence can change confidence but cannot delete the requirement. Changing the goal creates a new version with a reason. The meaning of “my” is supplied in this example. Learning to infer it belongs to Chapter 4.

## The whole project at once

Keep three levels of detail available. Each answers a different question.

| Level | What stays available | How it is used |
|---|---|---|
| Overview | Project boundaries, components, purposes, interfaces, active obligations, known risks, changed regions and gaps in coverage | Find where to look. A present file can have an unknown purpose. |
| Relationships | Versioned definitions, calls, reads, data flow, unresolved alternatives, tests, incidents and their dependents | Follow the consequences of a change and identify other decisions to reopen. |
| Exact evidence | Source bytes, configuration, executed queries, negative observations, results and proof records | Recheck a specific claim at the revision where it was made. |

A small overview should be immediately available. Detailed indexes and data can be loaded on demand. Every overview entry carries the revision it describes, its coverage and a route back to detail. A missing edge in an incomplete index means “unknown”. It cannot justify a claim that nothing depends on this file.

Different levels may coexist for the same concept. A save can simultaneously be a user goal, a database operation, a failure pattern and a design choice. One file tree is an inadequate model of that concept. Keep links from a goal to all relevant code, behavior, human preferences and evidence, even across module boundaries.

## Memory roles

| Role | What it remembers | When it changes |
|---|---|---|
| Working | The active question, competing explanations and detailed evidence currently needed | Attention can release detail while retaining references. |
| Episodic | What happened, in what order, to whom, under which project and model versions | Append corrections and later consequences. Keep the distinction between request order and commit order. |
| Semantic and associative | Concepts, relations and analogies learned from episodes | Version each interpretation. Similarity suggests a candidate link. |
| Procedural | Reusable methods and skills, applicability, costs, failures and tests | New versions compete with earlier ones. Old evidence remains attributable. |
| Preferences and experience | Whose preferences, choices, frustrations or trade-offs were observed, and in what situation | Keep explicit feedback separate from an inferred reaction. Chapter 4 judges significance. |
| Prospective | Outstanding promises, hard constraints, evidence owed and conditions for reopening | Persist across restarts until resolved, withdrawn or explicitly superseded. |
| Imaginative | Alternatives based on a specific snapshot, with assumptions and predicted consequences | Discard or retain the branch as a hypothesis. A real outcome needs a separate event. |
| Exact | Contents and provenance that make other memories auditable | Verify on retrieval. Mark missing material explicitly if it cannot be restored. |

These are roles over shared identities. No decision to use eight databases or a particular neural encoding has been made.

## How the parts communicate

Start with content-addressed artifacts and an append-only event log. Use SQLite for the first local reference implementation because the existing archives use it. Store relationship indexes, reverse dependencies and compact summaries as replaceable views. Reuse the Chapter 1 proposal and branch semantics. Project data must survive replacement of the current in-memory graph.

A read is scoped by project, branch, project revision, observation sequence and model version. A source revision alone cannot identify a changing database or the execution environment. Each claim records its goal version, required conditions, supporting and contradicting evidence, alternatives, coverage limits and expiry conditions. A missing resource, a query that returned no rows and an unobserved resource are three distinct states.

For each required condition, retain support and contradiction independently. The four cases are unknown, supported, contradicted or disputed. A current decision becomes eligible for separate verification only if all required conditions are supported in scope, no contradictions remain and required coverage is established. Empty requirements after a failed interpretation are unresolved. Memory cannot authorize an edit.

1. **Open a snapshot.** Parallel workers receive the same immutable basis, plus their own working sets and optional imagined branches.
2. **Zoom in.** Use inexpensive associations to propose a route. Expand the required evidence even if it is low ranked. If the budget runs out, return the remaining questions.
3. **Record an observation.** Preserve source, time, branch, origin and dependency versions. Follow reverse links to mark affected claims and summaries stale. Broaden invalidation where dependency coverage is uncertain.
4. **Publish a change.** Verify that every relevant version still holds in the resource's own commit operation. Keep conflicting proposals for review. A prior approval cannot silently migrate to a new snapshot.
5. **Resume.** Load a verified checkpoint and replay later committed events. Rebuild disposable views. Recover unresolved goals before resuming work. Never restore permission simply because a previous process once held it.

When a function moves or splits, preserve the original observation and create candidate links to its successors. A copied function can share all its bytes with an unrelated function. Use actual execution and project history to distinguish their roles. Keep competing identities when they remain indistinguishable.

## Forgetting and inventing new representations

Evict inactive working details and reproducible caches first. A summary cannot replace the last evidence needed for a live obligation. If retention rules require deleting evidence, remove it and mark dependent claims unavailable. A missing interval is part of the history.

A learned view may encode concepts in dimensions we cannot name. It must still point to the exact input versions used to produce it. Keep the previous view while comparing retrieval, transfer, compute and missed obligations. Promotion belongs to Chapter 8. This chapter supplies enough history to make that comparison possible.

[How Forma thinks](../thinking.md) proposes the open decision as the unit to resume after a restart.

## What already runs

[bridge.py](bridge.py) is a read-only demonstration joining two previously separate artifacts. It reads the [Flask archive](../perception/project/field/README.md), replays the [Chapter 2 history](../perception/audit/README.md) in the Chapter 1 runtime and verifies their relationship. It does not update a live project, infer new purposes or implement automatic forgetting.

* The final upstream snapshot contains 234 paths. All 22 tutorial files matched the original audit hashes. The candidate patch was reapplied in a disposable copy and all 22 resulting file hashes matched.
* The normal reader accounts for eight of eleven recorded receipt checks. Three altered readers were absent from the source archive. The bridge tried literal substitutions drawn from the archived test driver and accepted only exact file and project hash matches. All four reader versions were reconstructed. This is a recovery technique for this fixture.
* The walkthrough keeps 100 upstream snapshots distinct from temporary edited branches. The 33 decision events belong to the tutorial run based on snapshot 100. They are not 33 upstream commits.

To regenerate the walkthrough, run python -B bridge.py in this folder. To retrieve exact archived bytes for a specific path, run python -B bridge.py 100 examples/tutorial/flaskr/blog.py. The optional CLI path refers to the upstream archive. The viewer identifies overlays separately. This prototype reads existing trusted local artifacts and requires Git and Python.

## What an episode needs to retain

[Proposed experience model](../../experience.md). Link intent and alternatives to implementation, build, environment, measured behavior, rendered sequence, human response and later maintenance. Preserve separate evidence for engineering obligations and taste. An unknown link remains an explicit gap.

## Agreed direction for lifelong memory

Forma retains project-specific experience and general lifelong knowledge. A relevant experience should come to mind spontaneously when the underlying relationships recur, even if language, architecture and purpose differ. Record the original context so that a later analogy can be challenged. [Whole-system review and open design decision](../../architecture-review.md).

The proposed first implementation would keep each original episode local and reference transferable concepts, skills and failure patterns within permitted boundaries. Evidence of a useful analogy may guide a question immediately. Approval always requires current support. The scope of user-specific taste across projects remains open.
