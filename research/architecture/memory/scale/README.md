# How often should Forma store a complete project map?

13 December 2026 · [Results dashboard](report.html) · [Frozen decision rules](protocol.md) · [Raw measurements](numbers.json) · [Failure tests](stress.txt) · [Reloadable sample](sample.sqlite)

**Decision.** Use compressed checkpoints every 128 events in the next sparse-history prototype. Keep the interval configurable. The 32-event variant is preferable when reconstructing whole older versions is frequent. On the existing Flask sample a raw indexed map at every revision had the fastest historical map access. The original store remains available for comparison.

## What changed

[The new store](../checkpoint.py) inherits the event format, content store, stale-writer checks, branch rules and obligation logic from [the original](../store.py). It keeps the initial map and periodic maps, compresses them losslessly with zlib and retains every event and content blob. It caches up to two complete reference maps. On restart it verifies the event chain and builds an in-memory index of which revisions changed each key.

A question about a single observation follows the selected branch's ancestry until it finds that key's last change. It reads and checks the corresponding blob. This needs no full map. To open a whole old snapshot, the store checks the nearest saved map against the index, replays later changes and repairs a missing or invalid derived map from the event log. The directory of changes is still resident in memory. Long-lived keys can still require a long ancestry walk.

## Main results

| Workload | Original → every 128, disk MiB | Fresh process open, ms | Historical key p95, ms | Whole historical map p95, ms |
|---|---:|---:|---:|---:|
| Flask, 100 actual revisions | 11.41 → 8.96 | 16.30 → 25.73 | 14.61 → 0.237 | 12.67 → 16.75 |
| Generated, 1,000 paths × 256 events | 22.76 → 0.88 | 58.91 → 40.57 | 57.58 → 0.193 | 37.38 → 15.17 |
| Generated, 5,000 paths × 512 events | 222.55 → 5.16 | 134.56 → 95.24 | 94.96 → 0.209 | 91.09 → 61.01 |

On the largest workload, both periodic layouts met the frozen disk, restart and lookup gates. Every 128 saved 97.68% of database bytes. Peak build working set fell from 81.46 to 31.68 MiB. The old implementation kept 512 full maps resident. The indexed version kept two. Even the indexed uncompressed version with 512 maps on disk used only 32.01 MiB at peak during build. Most of the memory and point-lookup improvement comes from changing cache and index behavior. Compression and fewer snapshots primarily save disk.

On real Flask data, 622 distinct source blobs were retained and checked. That content limits disk savings. Opening the sparse store took longer and full historical maps were slower. The indexed full-map alternative took 1.04 ms at p95 for a whole map, compared with 3.31 ms at interval 32 and 16.75 ms at interval 128. No universal speed claim follows. For an already warm single key the original Flask store also won, 0.147 ms versus 0.225 ms at p95.

## What can safely be forgotten

After deleting all derived checkpoints, a single-key lookup still found the unresolved requester. Rebuilding an old map restored the missing checkpoint. After corrupting that checkpoint the next reconstruction repaired it again. Removing original reader bytes instead made the claim unavailable. A changed event was rejected on reopen. No test issued permission from memory.

Each of five layouts repeated the original interrupted transaction, branch isolation, stale writer, personality reset and missing actor regression. Each matched all 37 main states plus the imagined branch against full replay, including 150 claim state comparisons across layouts. The [sample migration](migrate.py) preserved all 38 event identities and every stored blob. The sample uses 188,416 bytes and retains one derived checkpoint.

## Measurement boundaries

The [runner](bench.py) used a fresh build and reopen process per workload and layout. All five produced the same terminal event hash per workload. Every reference map was checked against an independently accumulated input map. Source removals were stored as explicit nulls. Full replay was also checked at each workload's end. Previous tests used unique seeded metadata values for synthetic paths. No full-size synthetic source files were invented. The generated benchmark is about sparse reference changes.

The map cache was cleared for each of 100 random key reads. The change index and operating-system caches remained available. Warm measurements immediately repeated those questions. We timed 10 whole-map questions and only one process open per layout. Percentiles use the lower observed sample. Broad updates changed more than 20 entries and have few samples. The dashboard includes worst cases. Timings are local development evidence and include Python and SQLite costs. Generation and independent checks are excluded.

The store assumes a single writer, an intact root reference and trusted producers. Reopen rebuilds the change index from the full chain. Checkpoints help past snapshot reconstruction but cannot eliminate that cost. Snapshot eviction is not semantic forgetting. There is no bounded lifetime index yet, no proof of years-long scaling and no test of concept retrieval across languages.

## Replay and next step

Use Python 3.12 with psutil in this folder on Windows. Run python -B bench.py, python -B stress.py, python -B report.py and python -B migrate.py in order. The scripts use the existing Flask archive and the first-build database. New measurements replace numbers.json. The HTML report reads the measurements at generation time. The previous timing reports capture this run.

Next ask which memories become stale when an input changes. Measure selective invalidation against full reconstruction on the same obligations, including absent files and new query members. This addresses Chapter 3 consequence tracking before any learned prioritization.
