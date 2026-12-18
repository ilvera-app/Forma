# Two writers, one receipt and a mistaken confirmation

13 December 2026 · Chapter 2 stress test and Chapter 3 handoff

[Protocol](protocol.md) · [Race outcomes](race.txt) · [Raw pairs](pairs.json) · [Diagnostic results](diagnosis.txt) · [Feedback results](adaptation.txt)

**Decision.** Keep the order in which requests were issued, the order in which writes committed and the current version as separate facts. A successful save can be historical and already superseded. Treat learned advice as a way to prioritize checks. Preserve an independent verification path for every consequential claim.

## Two concrete failures

1. Two requests asked for identical text on the same row. A was durably recorded but never dispatched. B committed. We deliberately mislabeled the receipt as A, then restored the correct B just before the old verifier acquired the write lock. The old code returned VERIFIED for A. The earlier read of A survived even though the locked database showed B. This required an injected evidence fault and a controlled interleaving. Ordinary concurrency alone was not shown to cause this error.
2. Writer A's request was recorded first, then B's. B committed first. The previous verifier rejected the history because it assumed increasing issue order. Both edits were genuine.

[Revised verifier](locked.py) takes locks on the app and recorder in a fixed order before reading either history. It replays in commit order, joins each receipt to its issued request and an extra binding stored inside the write transaction, checks the materialized state and returns both a sequence number and whether that was the latest observed edit of that row. Its decision is scoped to that snapshot. Future modifications require a recheck. A missing journal entry can be corroborated by its twin. Contradictory copies trigger refusal. This path does not repair those copies. [Previous verifier](../live.py) remains available for regression reproduction on its earlier schema. The new verifier requires the additional binding table.

## Real application run

[Two-writer harness](race.py) uses a disposable copy of Flaskr, two application processes and a separate recorder database on the same host. All requests use one owner. The first 16 pairs force reverse completion. The next 32 send both requests while the verifier holds the database write lock. SQLite serializes commits. The scheduler decides which waiting write wins. There is no assertion that both application processes reached the lock at exactly the same instant.

| Observed in this run | Count |
|---|---:|
| Pairs with reversed commit order, including the 16 forced pairs | 31 / 48 |
| Confirmed after quiescence | 96 / 96 |
| Same-row pairs | 24 |
| Confirmed historical saves already superseded | 24 |
| Pending requests withheld during locked check | 32 / 32 |
| Missed stable commits in this run | 0 |

The original update route permits a later write to overwrite a prior one. The test detects supersession and does not prevent overwrite. Process exits were injected in recorder subprocesses before and after durable issue and inside the confirmation transaction. The supervisor and machine remained alive. The aborted confirmation rolled back. Reopening distinguished the uncommitted twin from its committed sibling. Other checks withheld on busy locks, missing receipts, missing second binding, disagreement, missing both journals, stale source and mismatched row state. No source changes persisted.

All of these guarantees rely on the integrity of SQLite, the verifier, the recorder and the trigger inputs. Both bindings use the same request identifier and share the app database. Corrupting the identifier at initial capture can fool both. There is no cross-machine transaction, continuous file lock or immunity to coordinated corruption. Production writes need an atomic version precondition when applying a decision.

## Can prediction guide the next check?

[Design](diagnosis.md) · [Estimator](diagnosis.py) · [Frozen table](policy.json). The test estimates fault likelihood and which single inspection will reveal the issue. It uses a smoothed frequency table, five supplied symptoms and three equal-cost probes. This is a small diagnostic model. The probes, symptoms and injected faults were designed by the researcher. It does not learn the semantics of a project or ask users questions automatically.

The 48 application pairs were divided into 24 training and 24 evaluation pairs. We generated 6,000 training draws, then 3,000 ordinary and 3,000 shifted evaluation draws. We swapped which channel suffered when simulated network or backlog conditions changed. These are repeated synthetic cases on a small trace pool.

| One inspection | Familiar conditions, 978 faults | Shifted conditions, 987 faults |
|---|---:|---:|
| Uniform random | 32.2% | 32.5% |
| Best single fixed probe on each set | 38.0% | 39.4% |
| Supplied symptom rule | 71.9% | 39.9% |
| Learned selection | 71.9% | 37.9% |

Anomaly probability retained value. Brier loss was 0.157 against 0.220 for a constant forecast, then 0.167 against 0.221 after the shift. Lower is better. At a probability threshold above 0.5 the model flagged only 344 of 987 shifted faults and raised 95 false alarms. Forecasts cannot replace verification.

[Exploratory follow-up](adaptation.md) · [Feedback simulation](adapt.py). On 20 new seeds, 256 fully diagnosed examples per seed raised mean first-check detection from 38.8% frozen to 64.7% refitted. Selecting between two supplied rules reached 69.7%. The second rule was designed with knowledge of the shift. This is evidence for testing simple adaptive baselines. It does not establish general self-improvement.

## When a human can help

For missing evidence, inspect the durable stores, retry under a lock and flag the unresolved claim if checks still disagree. A question about preference becomes useful when the record is clear but the desired outcome is not. For instance, once two different drafts are confirmed, ask whether to keep both versions or merge them. A preference does not prove the order of past writes.

[Conditional edit follow-up](../action/README.md)

**Original next decision.** Bind the verification snapshot to a conditional edit, then race another writer between the decision and its use. Require no stale edits, all uncontested saves to work and explicit handling of user intent when both versions deserve preservation. Keep the learned selector advisory.

## Replay

Use the [field environment](../README.md) with assertions enabled. Run race.py, diagnosis.py and adapt.py in order from this directory. The first script launches its own temporary application and recorder processes. The SQLite ordering and request IDs vary. Reruns overwrite pairs.json and policy.json. The text reports preserve the original run.
