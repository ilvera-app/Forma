# Identity after the labels disappear

**Finding.** In these generated Flaskr histories, 38 of 96 starting articles have a unique final position under the single-save assumptions. For every other article we constructed two histories with the same observations and different endpoints. No algorithm using only this evidence can always choose correctly between them. The number 38 applies to this sample and this observation model.

[Initial protocol](protocol.md) · [Results](results.txt) · [Follow-up design](follow.md) · [Follow-up counts](cadence.txt) · [Counterexamples](witnesses.txt)

## What the observer saw

Each of 12 scenes contains eight posts edited through the unchanged Flaskr update route. We read the public index without logging in, extracted heading and body, and shuffled the articles independently on each page. The observer received no IDs, author links, URL, date, original order or edit schedule. The harness knew which fields to extract. A separate signed-in view and database check supplied grading labels only. The author was the same for all posts. This is a controlled development study of a real tutorial app.

The assumed population is fixed. Each article can change at most one of two fields per interval in the first experiment. A local candidate shares either visible field. Global candidates are the edges belonging to at least one perfect matching. The [solver](match.py) follows alternating cycles and composes sets of possible destinations across intervals. We checked each of the 48 adjacent graphs against exhaustive assignment enumeration. Results are conditional on the edit rules. A document can change both fields over several intervals.

## Frozen comparison

| Method | Correct adjacent links of 384 | Correct final identities of 96 | Wrong final | Open final |
|---|---:|---:|---:|---:|
| Local compatibility | 136 | 32 | 0 | 64 |
| Repeated unique elimination | 148 | 32 | 0 | 64 |
| All feasible assignments | 150 | 32 | 0 | 64 |
| Force maximum similarity | 217 | 46 | 50 | 0 |

Global matching helped adjacent decisions and tied the simpler approaches on final recovery. It did not earn a mandatory place in the architecture. All 32 resolved endpoints were in the distinct-value scenes. Thirty ended with both fields changed. Repeated-value scenes yielded zero unique endpoints. Losing a view produced 21 inconsistent pages and seven wrong unique matches across the 15 accepted pages. Changing both fields at once can silently swap two identities. Delete and recreate can produce the same visible content with a different row. [Examples and Chapter 1 replay](controls.json)

## Follow-up on the same edits

More frequent snapshots alone gave no additional unique endpoints. With one capture per POST and explicit knowledge that at most one article changed, we compared counts of each visible pair. If one combination disappears and another appears, only those two groups may exchange a member. Duplicate occurrences stay ambiguous. We checked this method against exhaustive enumeration on 96 intervals across three scenes.

| Evidence | Distinct scenes | Repeated scenes | Both fields changed, all scenes |
|---|---:|---:|---:|
| Five views per scene | 32/32 | 0/64 | 30/63 |
| 33 views, original rule | 32/32 | 0/64 | 30/63 |
| 33 views, one-save limit | 32/32 | 6/64 | 34/63 |

Under the last condition, all 38 unique results were correct. Hiding every other frame while pretending the limit still held caused six wrong unique matches. An unexplained gap must invalidate the assumption. The experiment supplied the timing guarantee. It has not learned to establish it.

## An impossibility witness

In scene 4, after the first save two posts displayed the same pair (2, 4). Exchange their hidden identities at that instant and let them follow each other's future edits. Both histories obey the same fixed-population and single-save rules. Every field shown in every anonymous snapshot remains unchanged. The tracked post ends at (3, 0) in one history and (4, 3) in the other. We replayed both through Flaskr and compared all 33 public views as unordered heading/body pairs.

The [witness checker](witnesses.py) constructed and verified a pair for each unresolved start. In 51 of those 58 witnesses even the final text differed. The remaining seven witnesses changed the endpoint position. Only the example pair was rerun through the app. [All certificates and example histories](witnesses.json)

## Architecture decision

Keep the observation separate from the entity that may have produced it. Store the possible continuations, their shared facts, the assumptions and any gaps. A conditional link can guide exploration. It cannot authorize a write. Chapter 1 replayed ambiguity, resolution after restoring a view and renewed ambiguity after removing it. That harness supplied the updates.

[Selective identity capture](focus/README.md) tested event evidence, replacement and missed events. A visible match alone is insufficient to establish persistence.

## Replay

Use the [project environment](../README.md) from this directory. Run test_identity.py, cadence.py and witnesses.py in order with assertions enabled. [Fixture and grading](fixture.py) · [Initial runner](test_identity.py) · [Timing runner](cadence.py) · [Initial snapshots](scenes.json) · [Fine snapshots](cadence.json). All temporary copies were discarded and 22 source files checked. The initial run repeated with identical counts after extracting the shared fixture.
