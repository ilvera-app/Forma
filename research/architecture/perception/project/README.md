# Chapter 2 · Two tabs editing the same post

**Working project demonstration.** [Run](run.txt) · [Audit](audit.txt) · [Patch including the test change](proposed.diff) · [Protocol](protocol.md) · [Chapter plan](../README.md)

I chose the [Flaskr tutorial in Flask 3.1.2](https://github.com/pallets/flask/tree/2c1b30d0503cfb064f1cb252e6614a06915a362a/examples/tutorial). It runs real Python routes, templates and SQLite through Flask's test client. The supplied task maps the draft scenario to editing a post. The evaluation uses disposable data, simulated sessions and ordered requests. There was no browser, live deployment or independent benchmark. Flaskr has no built-in draft receipt. The proposed code adds it.

## A concrete failure · schedule 82

| Event | Original | Proposed version |
|---|---|---|
| Tab A opens post 1 | Original | Original, revision 6 |
| Tab B saves | Peer | Peer, revision 7 |
| A submits the old form | Redirect to index | HTTP 409, review requested |
| Stored and displayed body | Local one | Peer |

The original checks authorship when loading the post. Its update matches the post ID. The proposed transaction also checks owner and expected revision, advances the revision and inserts the receipt. A failed insert rolls back the edit. [Original trace](before.json) and [proposed trace](after.json) contain the form, row snapshots, response flags, expanded SQL for cases 0 and 82, and the questions asked. [File hashes and branch](manifest.json) pin the code and the supplied prediction. The branch predicts rejection of the stale edit. The observed state is checked separately.

## What transferred

Across 256 schedules per version, 16 stale edits replaced changed peer text on the original. All 16 were blocked on the proposal. Another 16 same-content saves caused review too. This is the cost of comparing revision numbers. The other 224 submissions redirected and persisted. A peer saving before the form opened is allowed.

The existing [observer](../discovery/search.py) received eight unnamed switches and a redirect bit. It identified zero relevant switches before and three afterwards. Those three correspond to another save, the same post and a save after opening. Each version took 64 observations and matched all 192 remaining schedules. A seeded random control using the same inference matched the changed app in 64 too. It remained undecided on the original at 80. Always predicting redirect scored 256 and 224 respectively. The observer never saw the scoring rule. A perfect forecast of a redirect alone cannot tell whether the save was desirable.

We supplied the intervention meanings, valid form submissions, four-input bound, test oracle, patch and expected result. The assistant wrote the diff. Forma did not discover the code locations or invent the repair. Rendering was checked by presence of stored text in the index HTML. The schedule is sequential and excludes simultaneous database locks.

## Lost reply

The harness discarded a successful response for submission R, then read a committed receipt for revision 7 after a peer saved revision 8. The lookup used account, post, submission and a digest of the submitted base and text. Another account reused R. The harness supplies the digest and performs the lookup. No browser retry UI was built.

[Audit](audit.py) replayed that trace and injected eight evidence faults. Revision alone made six false confirmations. Looking for an account filter made five. A hand-written adapter requiring this exact bound query and matching row made zero and withdrew its old ticket when scope disappeared. [Chapter 1 history](gate.json). This adapter is deliberately specific. General extraction of trustworthy links remains open.

## Compatibility and rollback

[Original](original.txt) passed 24 tests. [Unchanged tests on the proposal](compatibility.txt) passed 23 and failed test_update because the old request omitted edit context. That request now receives 409. [After migrating that test](migrated.txt) all 24 passed. Existing databases would require a migration. The experiment initializes a fresh schema and makes no production readiness claim.

A concurrent source edit in a disposable copy stopped the patch and survived the check. An injected interruption after editing exercised cleanup. Each copy was discarded and 22 source files matched their original hashes. [Chapter 1 regressions](checks.txt) passed. This checks the snapshot before application and does not lock a live checkout.

## Replay and next decision

Use Python 3.12 in this directory. The local checkout and environment are already present. To recreate them, clone https://github.com/pallets/flask.git at the linked commit into upstream, create a virtual environment and install [requirements](requirements.txt). Run python run.py then python audit.py in that environment. Run python ../../foundation/checks.py using the workspace Python with psutil. The scripts write JSON and print reports. Capture stdout for text files. Random form tokens and timestamps vary.

[Runner](run.py) · [Proposed edit](change.py) · [Application exercise](exercise.py). For Chapter 3 retain versioned file hashes, post, owner, submission, base, digest, actual revision, branch, event and observation identity. Keep the manually supplied mapping explicit.

**Chapter 2 stays open.** [Follow-up on the unchanged create route](links/README.md) tested discovery across Python, storage and display. Stable observation identity remains an explicit dependency.
