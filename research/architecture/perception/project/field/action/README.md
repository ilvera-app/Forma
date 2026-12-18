# Keeping a verified decision valid until an edit commits

13 December 2026 · Chapter 2 stress test

[Protocol](protocol.md) · [Record races](races.txt) · [Raw outcomes](races.json) · [Git tests](publish.txt) · [Previous verification experiment](../challenge/README.md)

**Decision.** Carry the exact proposal and the versions of everything it used into the write. Let the store decide if they still hold inside the operation that makes the effect visible. Keep the old proposal for review if they changed. A newer snapshot alone cannot justify applying an old plan.

## Record edits

The [gate](gate.py) adds tables and triggers to a temporary Flaskr database. The planner observes rows and an application epoch. It checks that same basis when recording the proposed owner, target, title, body, versions and random token. SQLite checks the binding again during the update. Success increments the target version and stores a receipt in the transaction. Deleted identities retain their version counters. A repeated token cannot commit twice. A busy writer can wait or retry with the same proposal, subject to all checks.

The [test](races.py) used Flaskr's actual HTTP update route through its in-process client for the initial failures and conflict response. Two independent SQLite connections from synchronized worker threads exercised the same database triggers in the 100 paired races. The writers shared one account. The scheduler can change which writer wins.

| Intervention | Observed result |
|---|---|
| Peer writes after original verification or a separate last read | Both controls overwrote the peer |
| Peer writes before the protected submission | HTTP 409, peer content unchanged and both proposals retained |
| 50 same-base pairs targeting one row | 50 commits, 50 requests withheld for review |
| 50 independent pairs | All 100 committed |
| Different dependency changed, target changed back, epoch incremented or ID reused | Old proposal refused |
| Changed account, target or payload, duplicate application | Refused |
| Writer process exits during effect | Neither write nor receipt persisted |
| Writer exits after commit before reply | Receipt survived and repeat application was refused |

A version comparison covering the whole database would have refused an unrelated edit. The narrower approach depends on **complete observation**. A deliberately omitted read let a stale calculation through. Routing that same read through plan_from_reads captured the extra dependency, refused the stale result and allowed a fresh calculation. This covers successful point reads. Queries about absence, result sets, filesystem changes and inputs read through other paths are outside this demonstration.

The proposal store, version counters, application epoch, actor binding, trigger definitions and observer are trusted. The epoch is an explicit database field. It does not monitor the filesystem. The harness supplies which edits are desirable, including a fresh illustrative merge. No autonomous resolution of intent was demonstrated. The earlier receipt verifier and this guard remain separate prototypes. A production integration must preserve the same basis from observation through verification and execution.

## Publishing a code change

[Git experiment](publish.py) cloned the pinned Flask history into a disposable bare repository. It staged the earlier proposed [Flaskr patch](../../change.py) and its revised upstream test. The four submitted files covered Python, HTML, the database schema and the test. The 24 tutorial tests passed with the migrated request contract. The working files were checked against the candidate tree. The full Flask framework suite was not rerun for this patch.

* An unconditional branch update displaced a peer commit to the same source file.
* The protected path bound the exact approved commit, the expected branch parent and a separate generation reference. A Git reference transaction checked and advanced the branch and generation together. It refused a substituted candidate, a stale parent and a managed move away and back.
* Ten concurrent publication pairs produced one winner each. All ten conditional restorations succeeded.
* An outside writer that changed the branch and returned to the original commit without updating the generation escaped detection. The final tree was the expected one, but the intervening history was invisible. Code that depends on that history needs all writers to participate or an independent record.

The protected resource is the Git branch reference. This does not protect uncommitted working-directory changes, an external deployment or simultaneous database effects. These tests provide no cross-store atomicity claim. The original checkout remained unchanged.

## Handoff

In project memory, retain the observed version, target, dependency versions, intended effect, authority, receipt and review state. If coverage of a dependency is uncertain, use the broader version guard or withhold the action. A conflict that changes the desired outcome warrants user input. [Dependency observation follow-up](../perception/README.md) tested absent files, query membership and configuration.

Run races.py and publish.py in this directory with the [field environment](../README.md). Both use temporary copies. They verify the protocol digest. The paired tests overwrite races.json. The Git experiment requires the local pinned bare clone.
