# When a reply disappears and the project changes

13 December 2026 · Chapter 2 evidence and Chapter 3 project memory

[Protocol](protocol.md) · [Live outcomes](live.txt) · [100 revisions](history.json) · [Import audit](audit.txt) · [Restored release tests](framework-tests.txt)

**Decision.** Keep request identity separate from content. Preserve both the request and the transaction outcome. Keep a replayable project snapshot beside the derived index. Use prediction to decide what to inspect. Confirmation requires evidence.

## Runtime evidence without a planned answer

The previous harness computed expected request histories in advance. Here a parent process creates each new request at runtime, records its revision, row, payload and unique identifier in a separate local SQLite database, commits that entry and forwards the request to a child. The child runs unchanged Flaskr routes in a temporary copy. A database trigger attaches the identifier to the write in the same transaction. The verifier joins committed identifiers to recorded requests, checks their order, reconstructs all projected rows from the origin and compares with a direct scan. The supplied request stream is synthetic, sequential and generated afresh. It is not production traffic.

| Writer interruption | Attempts | Confirmed | Left unconfirmed |
|---|---:|---:|---:|
| Ordinary response | 68 | 68 | 0 |
| Exit inside the transaction | 2 | 0 | 2 |
| Exit after commit before reply | 2 | 2 | 0 |

After each process exit the parent reopened both stores and started a fresh writer. The parent itself stayed alive. [Recorded attempts](live.json) use zero-based steps. At steps 9 and 10 two requests had identical content and target. Only step 10 committed. Swapping in step 9's identifier during the later audit conflicted with the retained confirmation. The second success did not establish the first.

I initially attached receipt creation to journal insertion. Recovery then attempted to create a receipt while replacing a missing record and failed. The final [runner](live.py) attaches the receipt to the actual post update. The complete rerun recovered a lost last journal entry and a single wrong writer. It withheld confirmation for two missing entries, a missing receipt, unknown or conflicting identifiers, two wrong writers and changed source. This covers the eight injected cases. The recorder tracks the submitted request, not whether the user intended it.

**Scope.** Both databases share one host. The ingress reference is trusted and the verifier assumes a single quiescent writer. It reads receipts before acquiring the verification lock. An identifier corrupted before any independent confirmation can remain ambiguous between identical attempts. The generated workload includes forced interruptions, repeated content and no-ops. We did not test machine power loss, simultaneous writers or coordinated corruption of all stores. A recorded absence does not establish what a user meant. The unchanged app can commit before the verifier runs.

## Larger project

The repository study uses 100 consecutive first-parent revisions of [Pallets Flask](https://github.com/pallets/flask/tree/2c1b30d0503cfb064f1cb252e6614a06915a362a) beginning at [7b5e176](https://github.com/pallets/flask/commit/7b5e176d1ab23e183d0403573358299ed6562dce). These are actual historical changes. This is separate from the live tutorial edits.

* All 24,533 file entries matched independent Git tree listings including file modes and object IDs. The 100 versions have 234 to 250 files each, 429 file transitions and 622 distinct content blobs. The archive occupies 11,890,688 bytes.
* Incremental and cold import analysis agreed. A second implementation inspected compiled Python import instructions and matched all 10,189 direct internal edge occurrences. It shares module naming with the index. The comparison covers literal imports in src/flask, including conditional imports. Dynamic relationships and semantic intent remain untested.
* A forced process exit during the fiftieth snapshot preserved 49 complete revisions. On restart a deliberately damaged cached blob was detected by its content hash and reloaded from Git. A revision-and-manifest equality check rejected all 99 preceding tickets. This is a narrow invalidation check.
* Restored snapshots 1, 50 and 100 to disk. Ran the framework suite only on the final snapshot, verifying imports came from the restored source. [Initial run](original-framework-tests.txt) with Werkzeug 3.1.9 had 487 passes, two skips and one failure. Matching the project's locked Werkzeug 3.1.3 gave 488 passes and two skips without source or test changes.

### Where time went

[History timings](history.txt) and [combined medians](audit.txt) exclude the first revision. Median Git delta and full listing costs were 111.69 and 110.91 ms. Median incremental import processing took 0.445 ms versus 247.30 ms rebuilding from in-memory blobs. The slowest incremental pass was 228.94 ms. Median paired Git plus import times were 114.95 ms incremental and 357.14 ms full. They exclude blob loading, SQLite persistence and separate audit work. Git was a separate process per request. The speed result applies to this index on this machine.

## When a question helps

An anomalous model prediction should trigger inspection of the receipt, replay and current state. A disagreement cannot establish which source is true. When the remaining uncertainty concerns the desired effect, ask a choice the user can settle, for example whether to preserve both drafts or replace one. A user's preference cannot retroactively establish a transaction. No learned anomaly detector or question policy was trained here.

[Two-writer follow-up and diagnostic feedback](challenge/README.md)

**Original next experiment.** Put two concurrent writers and the verifier on the same project timeline. Interrupt the recorder as well as the writer. Check whether stale evidence can pass across the gap between reading receipts and locking the verified state. Require zero false confirmations, and measure avoidable abstentions separately. The current results do not close the general concurrency or semantic continuity questions.

## Replay

Use Python 3.12, Git and [the isolated requirements](requirements.txt). The local history.git is a depth-120 bare clone of tag 3.1.2. The project checkout and Chapter 1 and 2 modules remain in their original locations. Run live.py, history.py, audit.py and suite.py in this directory. Preserve previous result files if comparing runs because live.py generates new examples. The 100 revision identifiers are in history.json.

[Collector](live.py) · [Snapshot writer](history.py) · [Independent import check](audit.py) · [Restore and test](suite.py) · [Local project archive](archive.sqlite)
