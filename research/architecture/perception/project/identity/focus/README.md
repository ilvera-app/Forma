# When to ask for identity evidence

[Replay all 640 saves](replay.html) · [Frozen protocol](protocol.md) · [Counts](comparison.txt) · [Stress outcomes](collection.txt) · [Previous identity problem](../README.md)

**Decision.** Preserve a set of possible continuations and ask for more detail at the first change that would make their current states diverge. This worked under the supplied one-write model. Keep it as a Chapter 2 example. Project-wide retention and retrieval belong to Chapter 3.

## Exactly what was measured

A known snapshot supplies 12 storage identities at the start of each of 16 new Flaskr sessions, 192 initial bindings in total. Each session runs 40 real sequential updates through Flaskr's unmodified route. A temporary SQLite trigger sees the old title and body and whether the new pair differs. It consults counts from the previous anonymous public page before deciding whether to log the row ID. It always records event kind and sequence. The tracker sees that event and the next public page as an unordered collection. A separate owner view and database check supply grading truth. Every strategy uses the same initial snapshots and full page observations. The selective strategy ran live. Comparison strategies replayed the same traces with different access to the grading IDs.

A resolved state is one known row's current title and body after a committed save. This does not recover screen position or identify the writer of a no-op. The prior anonymous-view study started with no bindings and used a different endpoint. Its scores are not comparable.

| Capture policy | Extra update IDs | Correct of 7,680 | Entire page state known after saves |
|---|---:|---:|---:|
| Never | 0 | 4,062 | 203 / 640 |
| Random matched by session, 50 runs | 170 | 5,372.14 mean | 230.28 mean |
| Whenever any duplicate exists beforehand | 423 | 7,680 | 640 / 640 |
| Changed value shared beforehand | 170 | 7,680 | 640 / 640 |
| Always | 640 | 7,680 | 640 / 640 |

All remaining main-run states were unresolved. No true value was excluded. The selective rule used 73.4% fewer extra update IDs than always recording. The best random run resolved 5,795. Per 160 saves the rule requested 0 IDs with fresh values, 19 with eight options per field, 68 with four and 83 with two. These are correlated observations on a controlled tutorial app. This is a hand-written policy. Trigger execution, two sampled fields, full pages and sequence checks still cost work. A raw integer key could be cheaper to store than this instrumentation. There is no total memory or speed result.

## Why this works

Take the difference between the old and new multisets, keeping duplicate counts. For 112 saves the content was unchanged. For 358 a unique row had the removed value. For 170 the removed value belonged to several rows. In session 5 step 10, rows 2 and 5 both held (0,1). One became (0,5). Either assignment would produce the same public view. The trigger supplied row 2. [Examples](examples.json)

With known prior state and a single update, each of the k matching rows is a possible writer, producing k distinct next states. A deterministic observer given only those views cannot distinguish them. The evaluator enumerated possible writers independently at every change. An extra distinction is necessary at each such split for immediate exact tracking under these assumptions. A full row ID is one encoding. It is not a lower bound on bytes.

## What failed

A plausible wrong ID silently assigned two rows incorrectly. With no ID at that split both rows stayed open. The tracker requires a trustworthy binding between the token and the actual transaction. A sequence gap withheld current knowledge until an independent snapshot. A rolled-back update left no event. Deleting and recreating identical content preserved the public values while the old identity ended and a new one began. Insert and delete IDs were always recorded in this separate stress case. A lost final event with no subsequent signal cannot be detected by this sequence check alone. [Stress trace and Chapter 1 replay](stress.json)

## Handoff

Keep row identity, current possible values, observed change, transaction origin, sequence, evidence conditions and missing intervals together. Treat unresolved and inferred state as advisory. A refresh restores the present and cannot reconstruct a lost event. [Restart, verification and cost study](../../continuity/README.md) tested the handoff. Bulk journal replay was fastest.

Run [collect.py](collect.py), [compare.py](compare.py) and [replay.py](replay.py) from this directory with the [project virtual environment](../../README.md). [Tracker](tracker.py) · [Raw evaluation traces](traces.json). The collector creates a disposable copy and verifies the pinned source manifest on exit. The replay embeds the captured examples and displays the reported comparison counts.
