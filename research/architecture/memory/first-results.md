# First build · What survived a restart?

13 December 2026 · [Protocol](first-build.md) · [Results](results.txt) · [Stored states](results.json) · [Memory database](memory.sqlite) · [Decision replay](explore.html)

**The first bounded memory route passed. Chapter 3 is open.** The new store separates the user's continuing requirement from the evidence that currently supports it. A design direction also survives independently of Forma's preference. This is a persistence result. It demonstrates neither learned taste nor autonomous discovery of what matters.

## One request across processes

The [runner](first.py) checks the original Chapter 1 event digests through the [bridge](bridge.py), imports the existing Chapter 2 request, and retains exact artifacts in [SQLite](store.py). The archived events are replayed in order. The original intent interpretation, receipt schema, five obligations and SQL adapter are supplied. Eligibility is calculated before comparison with the archived decisions.

| Event | Memory of this request |
|---|---|
| 10 | Evidence supports the requester's historic save of revision 7. |
| 12 and 13 | Revision 8 is the latest observed version. Revision 7 remains a supported historical save. |
| 15 | The reader no longer checks the account. The requirement stays present and the account link becomes unknown. The writer process stops. |
| Restart | A second process exits during an uncommitted transaction. A third process recovers the missing evidence, the still-open question and the selected creative direction. A simulated alternative stays on its own branch. |
| 17 and 19 | A good receipt restores support. A later receipt bound to the wrong account contradicts the claim. |
| 33 | The sandbox is retired. Earlier states remain inspectable. No live authority is issued. |

The first imagination test referenced a future observation before its bytes had been imported. The corrected test stores a hypothetical premise only on its branch. The store rejects a direct attempt to put that tagged premise into observed history. It also refuses silently dropping the actor requirement from an existing claim. An intentional change of requirements needs a new claim identity.

## What was measured

- All 37 main history states matched replay of the event log. These are 33 prior events plus four memory updates. All 22 original and 22 candidate files were retrievable by verified content.
- All 11 earlier judgments matched, five supported and six withheld. Deleting the reader artifact or corrupting its supporting record withheld eligibility. Stale writers were refused.
- The example distinguishes a restrained brand, a single expressive launch, a later change of direction and a favorable assessment outside Forma's preferred style. Resetting that preference preserved the selected direction and kept unmeasured outcomes unknown. The creative assessments are fixtures. The test only checks whether their scopes remain separate.
- A single database open took 5.28 ms. Across 101 reads, warm inspection of the claim took 1.91 ms median, 2.10 ms p95 and 2.28 ms maximum. The database was 311,296 bytes. Reference lookup and reconstruction timings are separate in the report. An in-process cache lookup is a smaller task than verification. No large-project performance claim follows.

## Quality review and limits

The archive and exact-content store are linked. The display is still a static historical walkthrough. The new store keeps a full reference map for each event, so its growth cost is unqualified. The active branch and evidence producers are trusted. Hash checks do not establish that an observation was true. No capability to issue approvals exists in this store. Historical eligibility means only that the recorded conditions were supported at the selected point. A live edit needs fresh verification.

The source of the required actor is manually supplied. Learning the requirement, deciding whether something is beautiful, cross-project recall, dynamic dependency discovery, memory pressure, branch reconciliation and independent transfer all remain open. No new input-selection benchmark was run.

**Next decision.** Compare full reference maps with periodic checkpoints and incremental changes on growing histories. Preserve the same answer and exact history under both. Measure recovery time, bytes and invalidation cost before picking a layout. Keep the existing missing-actor example as a required regression.

Run python -B first.py here to rebuild the sample database and results.json from the local artifacts. Run with assertions enabled and Git available. The program writes only sample data in its own directory and disposable test copies. The stored timing report captures the audited run.
