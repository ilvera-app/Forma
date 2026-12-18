# Finding a procedure in memory

16 December 2026 · [Explore results and build costs](inspect.html) · [Architecture decision](../../PLAN.md)

## Decision

Keep the executable archive. Index it using multiple views of behavior. At this scale the best general choice is the full twelve-route index. The learned two-route variant makes sense if index space is scarce. Procedure deletion has not earned promotion. For code, use graph links to propose a shortlist and keep verification separate. Neither path is connected to automatic editing.

## 65,536 executable procedures

An entry is a reachable finite machine with 16 states, four actions and no stored output labels. This is a deliberately bounded mathematical experiment. The archive is generated, not 65,536 coding problems solved by Forma. Half of the machines are close relatives with a transition changed. Others are independent. Distinct reachable tables are checked after canonical state numbering. A request gives access to a fresh binary or four-valued output function on paths. No procedure name, identity or hidden state is provided.

The learner compares how pairs of paths respond to further actions. It selects continuations using simulated alternative readouts on the archive. It builds twelve hash tables from different groups of paths. Hash keys encode which paths look equivalent under those tests. A small number of matching buckets proposes possible state machines. A candidate still needs a newly fitted output map and an independent check against observations.

[The selective index](../../forma/sparse_routes.py) rehearses eight alternative sensor assignments per procedure. Its primary route balances expected collisions with bucket length. The backup penalizes views that failed on the same simulated assignments. This is data-driven routing under a designed cost function. The program does not invent the cost function, number of slots or probe budget. The learner enumerates the archive when building an index. Ordinary lookups do not enumerate it.

### Results and controls

[Locked results](scaling/summary.json) · [Counted, interleaved timing replay](scaling/replay.json) · [Queries and generator](../../studies/scaling_owner.py)

| Method | Exact / 1,024 present | Mean candidates when present | Route entries | Build s | 1,280 queries s | Total s |
|---|---:|---:|---:|---:|---:|---:|
| Full scan over packed constraints | 994 | 65,536 | packed mask | 0.64 | 5.73 | 6.37 |
| Keep all twelve routes | 989 | 6.86 | 786,432 | 1.91 | 0.69 | 2.60 |
| Keep two fixed routes | 961 | 4.21 | 131,072 | 1.16 | 0.65 | 1.82 |
| Learn two routes | 971 | 2.65 | 131,072 | 5.68 | 0.65 | 6.34 |
| Frozen at 32,768 procedures | 480 | 1.37 | 65,536 | 2.25 | 0.41 | 2.67 |

All five methods rejected all 256 absent cases. There were no incorrect submissions on the 1,024 present cases. Unsolved cases are included as abstentions. The learned variant withheld 53 present cases. Its largest shortlist was ten, under a limit of 24 posting visits. It opened at most eight executable tables for verification. The full scan examines every compressed constraint row, even though only surviving procedures need opening.

Frozen memory deliberately lacks the second half of the library. It solved 480/512 on the original half versus 487/512 for learned routing. Its lower total cannot be credited to superior intelligence in the updated system. The same-size comparison against two fixed routes is more informative. Selecting routes gained ten correct answers while costing more to build. The twelve-route index retained another 18 correct answers. Removing five sixths of the pointers does not remove five sixths of the archive bytes.

Timing is from one randomized interleaved replay after locking results. It includes fitting the index and query processing against a local simulated observation function. It excludes loading shared archive inputs, database export and independent grading. The original owner/worker timings, including communication, are available in the locked results. Index construction varied with load. For example, selective construction originally took 12.52 s. The fastest query-only result is not necessarily the best overall result. The replay uses a counting wrapper to check actual table reads and reproduces all choices and probes.

### Why verification matters

The [initial 16,384-machine experiment](behavior/summary.json) returned 13 wrong answers on absent targets. The [next independent archive](certified/summary.json) reached 1,000 exact answers of 1,024 present and zero wrong on 256 absent. The full scan reached 1,002. The larger study above changed the archive, projections and memory budget again.

The [certificate](../../forma/certified_index.py) relies on a deterministic, resettable target with at most 16 reachable states. For each candidate state it finds an access path. A set of distinguishing continuations must produce 16 different response vectors on those paths. The target must therefore have at least 16 distinct states. With the upper bound this gives a bijection. Every access path followed by each action must match the predicted successor on every distinguishing continuation. The empty continuation checks visible outputs. These properties imply equivalence by induction on path length.

The owner permits at most 512 distinct terminal observations per query. Selective retrieval averaged 350.3 observations on present cases, so the low candidate count is not the whole cost. Insufficient evidence, indistinguishable states or an exhausted budget can lead to abstention. The guarantee does not apply to arbitrary code, unknown state bounds, nondeterminism, or incorrect sensors.

### Durable artifact

[Full index](scaling/all-routes.sqlite) · [Compact index](scaling/learned.sqlite) · [Python loader](../../forma/disk_index.py) · [Restart check](scaling/restart.json)

The [full index also reproduced all 1,280 decisions](scaling/all-restart.json) and occupies 19,415,040 bytes. The compact 7,835,648-byte SQLite file contains transition tables, keys, pointers and probe definitions. No scored answers or learned output labels are required. Reopening it reproduced the complete 1,280-case prediction and measurement ledger. From the Forma directory you can load the saved index as follows.

    from forma.disk_index import DiskIndex
    index = DiskIndex("results/retrieval/scaling/all-routes.sqlite")
    try:
        result = index.retrieve(observe)
    finally:
        index.close()

The callback takes a tuple of action IDs and returns a small integer observation. Use only under the contract above. An index value of None is an abstention.

## Real Python references

The task is to rank the actual static reference removed from a caller. The target itself must be in the archive. The worker receives hashed context tokens, argument features, keyword hashes and IDs of other resolved callees. It receives no file identity or target ID. The source extractor drops the masked call path from the word features. Other code can give strong clues, as intended. A hit means the source reference appeared among five suggestions. It does not certify the code, establish dynamic dispatch, or show that a patch was written.

On the first [79,783-procedure archive](code/summary.json), the compact index found only 854 of 4,724 hidden calls in its first five. The full index found 952 and frozen found 866. We kept that negative result. A new [routing and ranking implementation](../../forma/call_routes.py) uses a small candidate set, argument compatibility, word overlap, prior call evidence and graph connections. A boosted classifier learns from three out-of-fold shortlists constructed exclusively from early examples. Later exposures update associations and frequency estimates. The ranker stays fixed. The following two tests used separate code collections with the same algorithm, trained independently.

| Method | 17 packages, 22,571 definitions | Python standard library, 29,501 definitions |
|---|---:|---:|
| No learned reranking | 344 / 1,480 | 292 / 1,452 |
| Same model, no graph features | 450 | 406 |
| Frozen after early experience | 525 | 457 |
| Arbitrary retention, same pointer budget | 545 | 484 |
| Compact index plus learned ranking | 543 | 499 |
| Keep all postings and score all IDs | 587 | 554 |

The compact system examined 277 and 278 distinct candidate IDs on average. At most 24 routes with 24 postings each feed 48 reranking slots. Full scoring still uses the same 48-slot ranker. Compact retrieval kept 254,597 of 588,010 pointers and 209,490 of 570,498. It retains definitions and association metadata for reranking. Pointer counts do not measure total RAM. Compact query time was 2.84 and 2.35 seconds versus 3.59 and 3.29 for the full methods. With training and index construction included, the totals were 11.21 and 9.74 versus 11.46 and 10.44 seconds. The simple retention priority is not a consistent winner over arbitrary retention.

[Package results](transfer/summary.json) · [Standard library results](stdlib/summary.json)

### Did Forma infer useful links?

The graph uses directly observed references and co-use. A second step proposes connections through shared neighbors, discounting hubs. To isolate that step, the [post-hoc ablation](../../studies/link_ablation.py) replayed the trained compact baseline exactly, then removed indirect routes and their features.

| No observed link from any visible peer to target | Direct only | With inferred links |
|---|---:|---:|
| [Package calls](transfer/comparisons.json) | 92 / 387 | 147 / 387 |
| [Standard library calls](stdlib/comparisons.json) | 68 / 234 | 130 / 234 |
| Combined | 160 / 621 | 277 / 621 |

The gain was 117 additional hits net, comprising 122 gains and five regressions. File-level bootstrap intervals for the top-five improvement were 9.64 to 19.45 percentage points and 18.72 to 34.20 points. This is evidence for inferred relationships. It does not mean every inferred link is correct. The two-hop rule is programmed. The neighbors and ranking are derived from data.

### Independence and limitations

Caller bodies are separate from archive definitions. The owner splits callers by source file, filters duplicate caller bodies and identical requests, then evaluates one masked reference per qualifying caller. No scored query is used to update the ranker or index. Package assignments are deterministic partitions, not historical timestamps. Package and file metadata are excluded from ranking. Ordinary identifier tokens can still reveal a library. Static name resolution is approximate, particularly around inheritance, decorators, aliases and shadowing. Tests exclude unresolved calls and do not represent unrestricted coding requests. All benchmarks are locally authored. Workers share the host filesystem. Owners lock manifests and predictions before grading. Results from later designs should not be read as a direct improvement over a different cohort.

The procedures in the mathematical archives are independently generated. The code collections are parsed from installed Python source, with structural features stored locally. Neither study demonstrates end-to-end software engineering.

## Reproduction

From the Forma directory, the following commands replay saved assessments. Acquisition runs use sealed output files. Use fresh output locations for new timings.

    python -B -m studies.retrieval_restart
    python -B -m studies.retrieval_full_restart
    python -B -m studies.link_ablation 0
    python -B -m studies.link_ablation 1
    python -B -m studies.retrieval_view

The original interleaved timing replay lives in studies/retrieval_replay.py. Its timestamp-dependent output is sealed. The six owners are studies/behavior_owner.py, certified_owner.py, scaling_owner.py, index_owner.py, route_owner.py and stdlib_owner.py.

**Next gate.** Recover missing candidates before reranking. Evaluate adaptive widening only when early evidence is weak. Compare it with the complete multi-route index under equal observation and total-time budgets, including absent procedures. Promote it only if the saved work offsets missed answers on independent projects.
