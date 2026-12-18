# Continuity through a changing Flaskr project

13 December 2026 · Chapter 2 reliability and a first Chapter 3 demonstration

[Protocol](protocol.md) · [All seven revisions](runs.txt) · [Fault results](faults.txt) · [Learning audit](audit.txt) · [Execution traces](lineage.json) · [Costs](cost.txt)

**Decision.** Keep a complete transactional record for the supported writes. Allow learned attention to select extra evidence during reasoning. Require a separate check before a model result is eligible for use. On restart read the local journal in bulk. Keep recovery and prediction separate in the architecture.

## What can actually be guaranteed

For a locked SQLite snapshot, the checker accepts a proposed current map only when its keys and (title, body) tuples equal the rows read directly from that snapshot. An initial map, an ordered request list and a versioned journal supply a second reconstruction. Each expected edit must be represented by at least one matching journal entry with the correct sequence, revision, identity and old and new values. Applying such an entry to a matching prior map preserves equality with the simulated history by induction. Admission also requires equality with the final authoritative map. This is exact within the stated representation. A result expires when its version or database state changes.

**Trust boundary.** This assumes correct SQLite, stable input and verifier code, serial edits, trustworthy initial data, complete source scans, a trusted ordered request reference and sound equality and hashing. The demo checks source hashes at both ends. It does not lock the filesystem or detect a change that was reverted between scans. It checks the recorded projection, not every possible side effect, post metadata, permission, or the user's intended semantics. The unmodified app commits first. A verifier refusal withholds confirmation and does not undo an existing app write. A real action would need a version guard in its own transaction.

The collector adds a trigger to the temporary database. It records two copies and a counter in the same transaction. An injected failure during the second insert rolled back the edit and both records. Both copies share one database and one trigger. They cannot protect against loss of that database or every common failure. Original files were unchanged.

## Credible but incorrect evidence

| Injected problem | Result |
|---|---|
| Lost last event, erased primary, or interleaved gaps | Rebuilt from surviving matching copies and checked the repaired history again |
| Actual writer 2 replaced by equally plausible 14 | Repaired from the other copy and request evidence |
| Both witnesses missing or both binding the wrong writer | Withheld confirmation |
| Same visible page, two assigned rows exchanged | Rejected by the authoritative scan |
| Counter drift, unannounced source edit, stale revision, missing request or snapshot drift | Withheld confirmation |
| Both journals and local requests rewritten to agree | First version missed this. Final version rejected it using the parent reference |
| Every witness including that reference changed consistently | Wrong historical writer still indistinguishable. Current contents remained correct |

The failing [first run](before-anchor.txt) motivated [the request witness](anchor.py). The parent derives commitments from a deterministic workload before each session. This is an instrumented experiment. It assumes an independently trustworthy reference rather than solving its acquisition for arbitrary projects. A production system would need a separately retained receipt log and recovery boundary. A hash supplied by the same faulty source cannot establish the truth. If all traces of an event disappear, no inference algorithm can establish that it occurred.

In the bounded audit, four identified rows each held one of three visible pairs. All 81 initial states, four write targets and three new values gave 972 transitions. All 78,732 candidate-map comparisons matched the independent check. All 648 wrong but plausible reconstructions were rejected. This tests the current-state comparison, not the entire application in every world.

## Can attention learn?

[Training](learn.py) used the earlier 640 saves. For each save the harness simulated withholding and requesting identity. It charged one unit for a request and ten for failure to uniquely reconstruct the next state. The model sees unordered multiplicities and their differences. A supplied search considers predicates with up to two threshold comparisons. Neither writer nor the earlier hand-written decision is a model input. The [frozen policy](model.json) learned to ask when a previous count of at least two decreases. On the supplied one-edit model this is equivalent to the previous split rule. The 272 checks include all 136 possible old-source and old-destination count pairs for a change among 16 rows, plus unchanged controls.

| Strategy | Extra identity lookups for prediction | Complete proposals out of 280 |
|---|---:|---:|
| Always | 280 | 280 |
| Learned | 106 | 280 |
| Earlier hand-written rule | 106 | 280 |
| Matched random, 100 schedules | 106 | 226.68 mean, 234 best |
| Never | 0 | 174 |

Every event still gets fully logged and independently checked. The 62.1% reduction applies only to prediction lookups. Comparison cases use the same verified prior state per step. The learner did not invent its own features, training objective or verification. It tied the supplied rule. These are fresh generated edits from the same app and task family.

## Change and restart

The experiment indexed and stored all 22 to 24 files in the Flaskr tutorial project. Each revision ran the same 24 upstream tests in a new process, followed by a fresh process reloading the prior committed history and performing 40 additional updates. All 168 test executions passed. The six prior approvals expired at their next manifest change. The runner retained the Chapter 1 runtime through serialization, and separate fresh interpreters restored the project index and application state. All seven source snapshots were reconstructed on disk and verified. No tests were modified.

| Revision | Supplied change | Observed edit path |
|---|---|---|
| 0 | Original | blog.get_post and blog.update |
| 1 | Move module and fix import | posts.get_post and posts.update |
| 2 | Rename reader | posts.find_article and posts.update |
| 3 | Rewrite validation and return expression | Same selected roles |
| 4 | Extract write helper | storage.save_edit executes the update |
| 5 | Add identical alternative helper | Two syntax matches. Only storage.save_edit executes on this request |
| 6 | Merge write back into route | posts.update executes the update |

The [replay](lineage.py) followed actual SQL call stacks and checked persisted and rendered changes. It confirms the observed role for this route. It does not prove complete semantic equivalence. The static dependency index checked a supplied list of required modules and templates, using Python syntax, simple template references and file hashes. Coverage of dynamic dependencies and arbitrary concept splits remains open.

## Cost and next decision

Over the six changed versions, median full index computation took 25.14 ms and incremental computation 4.02 ms. Worst revision medians were 32.11 and 6.94 ms. These are parse/index measurements on already read bytes. The archive used 84,695 bytes and the instrumented SQLite file 94,208 bytes. Python allocation peak during combined reconstruction and index validation was 368,464 bytes, excluding the already loaded archive.

A separate seven-repeat warm replay benchmark over 280 updates measured 1.22 ms for a bulk read, 71.73 ms for direct individual reads, 65.26 ms for the hand-written rule and 70.17 ms for learned selection. The bulk method benefits from sequential access and skips hypothesis search. These costs exclude full verification, journal creation and app execution. Keep the efficient direct method when evidence is already local. Reserve a learned strategy for a measured advantage on a more expensive observation task.

**Status.** The tutorial demonstration covers a full small checkout across restarts. Chapter 2's general evidence boundary and Chapter 3's larger-project memory evaluation remain open. [Live recording and larger history](../field/README.md) replaces the deterministic plan and tests writer interruptions. Concurrent changes remain open.

## Reproduce

Use the [existing project environment](../README.md). From this directory run learn.py, run.py, audit.py, faults.py, lineage.py and cost.py in that order with the virtual environment's Python and assertions enabled. Capture stdout for text reports. Training and the protocol have saved digests. No external service is required for a rerun with the local checkout and environment.

[Version runner](run.py) · [Memory and mutations](memory.py) · [Session](session.py) · [Verifier](verify.py) · [Fault injection](faults.py) · [Independent comparisons](audit.py) · [Timing](cost.py) · [Snapshot archive](memory.json) · [Chapter 1 history](tickets.json)
