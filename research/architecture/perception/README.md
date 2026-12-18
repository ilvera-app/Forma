# Chapter 2 · Perception and action

**Open · [Integration audit](audit/README.md) · [Replay evidence](audit/report.html)**. One controlled route passed. [Native receipt transfer](transfer/README.md) passed with supplied inputs. [Final selection test](transfer/selection/README.md) failed on missing actor evidence. Independent transfer stays open. Experiments paused. [Chapter contract](../chapters.md) | [Previous runtime](../foundation/integration.py) | [Roadmap](../../12-architecture.md)

Can Forma show why it believes a particular person's draft was saved, then safely change the code responsible for that belief?

### Remaining decision

The controlled edit and rollback route passed. The [Django selector](transfer/selection/README.md) missed the actor when calibration omitted it. [Chapter 3 ownership tests](../memory/ownership.py) replay its six saved field selections against an explicit requirement. This protects the decision once the requirement is known. It does not repair selection.

Return after Chapter 4 can express whose save the goal concerns. Before testing, freeze a fresh project with a native receipt, expected outcomes and a probe budget. Require the system to identify the necessary fields without a supplied correspondence, refuse ambiguous or missing owners, and confirm valid cases. Require zero false confirmations, successful positive controls, conflict detection and exact rollback. Keep the 240 previous checks as development regressions. Independent transfer stays open until demonstrated.

[Perception mathematics, results and counterexamples](perception.md)

[Discovering a relationship and its participants, including a failed assumption and recovery](discovery/README.md)

[Real project demonstration, patch, compatibility failure and rollback](project/README.md)

[Cross-layer discovery and stress results](project/links/README.md)

[Identity without edit links, including indistinguishable histories](project/identity/README.md)

[When to ask for more detail](project/identity/focus/README.md) | [Replay 640 saves](project/identity/focus/replay.html)

[Verified continuity, learned attention and seven changing project versions](project/continuity/README.md)

[Recording edits as they arrive and tracking 100 Flask revisions](project/field/README.md)

[Concurrent writers, recorder interruption and learned diagnostics](project/field/challenge/README.md)

[Conditional edits and Git publication under competing writes](project/field/action/README.md)

[Missing dependencies, external conditions and guarded rerender](project/field/perception/README.md)

## First decision

Start with the evidence behind one claim. Chapter 1's walk manually changes input 13, whether the reader is account scoped. Inputs 14 and 17 supply receipt presence and revision. Replace these supplied answers with observations. Keep the existing confirmation gate. A missing link must leave the claim unresolved. A saved revision need not be the latest revision.

[SQLite diagnostic](probe.py) · [Nine observed outputs](probe.txt). Run python probe.py here. With only A's receipt, both a correct read and a read missing the account constraint return 7. With only B's receipt, both a missing constraint and a constraint bound to B return 7 for a request from A. With both, even the wrong binding returns the same single revision as the correct read. Checking the answer or spotting an account field alone is insufficient. These are constructed examples, excluded from qualification. The diagnostic tests SQLite behavior only.

## Proposed build order

1. **Capture one real run.** Select and pin an existing local checkout with a runnable write, receipt and visible status. Record its origin, revision, request verbatim and baseline tests. If the project lacks one of these, label any fixture and keep the real-project gate open. Use disposable data. Keep the Chapter 1 timeout, revision 7 and later peer edit as the running design example.
2. **Trace the claim.** Follow the requesting account, draft, request and revision through the actual bound values, stored record and displayed status. Show each link as observed, inferred, supplied or unknown. First deliverable is a side-by-side trace of a valid and a misleading confirmation, including the exact evidence that changes the decision.
3. **Act in isolation.** Propose a diff, predict the affected claim on a branch, apply only to a disposable copy at the recorded revision, run the project and compare the actual response with the prediction. Recheck the revision before applying. Stop on conflict. Discard the copy and compare original file hashes with the baseline. Preserve any concurrent user edit.
4. **Stress and review.** Freeze cases and scoring before independent runs. Include missing scope, wrong binding, reused IDs, absent evidence, later peer edits, conflicts and interrupted tests. Compare against result-only and filter-presence checks. Require every supported positive control to confirm, zero false confirmations, zero stale permissions, all conflicts surfaced and byte-identical originals in uncontested runs. Publish counts, failures, supplied mappings, timing and replay instructions. Rerun Chapter 1 checks.

## Boundary records

| Producer to consumer | Record and source | Allowed effect and failure |
|---|---|---|
| Request to goal | Original words, request ID, candidate obligations and ambiguity | Ask if different interpretations change the permitted action. Never infer permission to overwrite. |
| Checkout and runtime to graph | File hash and span, execution ID, bound values, row identity, UI event and versions | Propose links. Missing or conflicting evidence blocks confirmation. |
| Graph to editor | Base hashes, proposed diff, expected change and supporting records | Sandbox only. A changed base requires review. |
| Runner to graph and user | Test status, observed response, diff and rollback hashes | Withdraw dependent claims on contradiction. Preserve the goal, timeout and independent evidence. Report unknown outcomes. |

**Exit** requires a replayable request-to-edit-to-rollback demonstration and the stress report. Hand Chapter 3 the identities, evidence links, versions and unresolved dependencies to retain. Whole-project indexing, learned taste and autonomous retraining belong to later chapters.
