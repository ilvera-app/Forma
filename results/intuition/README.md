# Faster reasoning with measured quality checks

15 December 2026 · [Interactive comparison](inspect.html) · [Initial protocol](../../studies/INTUITION.md) · [Confirmation](../../studies/GUARDED.md)

**Decision.** Use certified elimination for first encounters and a compiled planner for repeated goals on a frozen model. Keep the unguarded classifier, learned reciprocal ranking and transfer by local repair experimental. The existing coding engine and deployment weights are unchanged.

The improvement comes from three distinct mechanisms. A supervised student guesses a search strategy. A proof rules out impossible memory sizes. A compiled index preserves the reasoning needed for new questions about a previously learned system. These have different guarantees and costs.

## First encounter

The [strategy trainer](../../studies/train_intuition.py) uses 236 earlier acquisition archives, including unsuccessful searches. It predicts the earlier solver's strategy from the first 121 observable responses. The features describe recurring effects and how many histories can be distinguished. The [size trainer](../../studies/train_sizes.py) uses 172 consistent teacher programs to rank plausible memory sizes. Both export tree ensembles as data, with no imported task answers, generator labels or reference states. The strategy classifier scored 86.4% on out-of-bag training predictions against 41.1% for shuffled labels. These numbers measure imitation only.

In the first [96-system study](mixed/summary.json), the previous expensive hybrid solved 371 of 384 requests in 83.47 summed worker seconds. Fixed pruning reproduced its graph and measurements on all 96 in 25.36 seconds. The [unguarded student](../../forma/quick_reason.py) reached 20.57 seconds but solved 369 requests and introduced two wrong offers. The shuffled-label control solved 371 in 26.01 seconds. The raw speedup failed the quality gate. [Request-level audit](mixed/audit.json)

In the new [72-system confirmation](confirmation/mixed/summary.json) the [guard](../../forma/certified.py) allows a suggestion to bypass a branch only if measured responses contradict every allowed size in that branch. For example, ten histories that pairwise disagree on a continuation under matching conditions cannot fit into nine hidden states. When the evidence does not justify a shortcut, the original reasoning order applies. Newly measured distinctions also remove impossible candidates later in the search.

| Policy | Seconds | Correct /288 | Wrong | Held | Exact worlds /72 |
|---|---:|---:|---:|---:|---:|
| Previous hybrid | 61.06 | 279 | 5 | 4 | 67 |
| Fixed lower bounds | 19.19 | 279 | 5 | 4 | 67 |
| Incremental proofs alone | 15.64 | 279 | 5 | 4 | 67 |
| Guarded student | 15.65 | 279 | 5 | 4 | 67 |

**3.90× faster with identical behavior in this comparison.** Every graph, charged measurement sequence, goal outcome and forecast agreed. Both matched 9,128 of 9,216 unseen trajectories. The guarded version was faster on 71 of 72 systems. CPU time fell from 58.83 to 14.66 seconds. The student suggested a certified direct switch to general reconstruction twice and a visible-context shortcut 24 times. The control without learned scores was just as fast, so there is no evidence for additional acceleration from the classifier at this quality level. [Audit](confirmation/mixed/audit.json)

## Repeated goals on a fixed world

The [planner](../../forma/reflex.py) compiles shortest witnesses between states and bit masks for future conditions. The index knows the learned model and receives no future requests during compilation. It is not a cache of answered requests. For one known starting history with no intermediate invariants, the default action order, single-digit symbols and sufficient work allowance, equal-length plans have equal serialized size. Breadth-first traversal preserves the original tie-break. A new conjunction selects the earliest reachable acceptable state. Multiple possible starts, custom controls, longer tests, small work limits and other unsupported contracts fall back to the original planner.

[Fresh requests](warm/summary.json) used 94 consistent teacher graphs from the first cohort. Two systems had no eligible graph. Each received 64 new requests with fresh histories, including negative conditions and impossible targets. The original, uncompiled forward search and compiled planner agreed on **6,016 decisions** including plan trees, scope and holds. Internal visit counts intentionally differ. Another 2,256 boundary and fallback comparisons passed. A [randomized differential check](differential.json) on 60 additional graphs agreed on all 1,440 decisions, including 836 holds. [Timing test](../../studies/warm.py) · [Audit](warm/audit.json)

| Planner | Mean time per request |
|---|---:|
| Original | 151.61 microseconds |
| Forward breadth-first search | 30.22 microseconds |
| Compiled index | 13.14 microseconds |

Compilation averaged 0.732 ms per model. The speedup is 11.54× over the original planner and 2.30× over direct forward search before setup. At 64 requests per model the measured speedup over the original including setup is 6.17×. Average setup pays back around six requests against the original and 43 against direct forward search. All methods returned 5,692 correct results, 99 incorrect proposals and 225 holds. Exact reuse preserves mistakes in the learned model. Physical replay and storage are separate costs.

## Reciprocal influence

Both memories can depend on the other's private signal. The [learned ordering](../../forma/quick_pair.py) scored 92/160 in the [40-system test](mutual/summary.json), the same total as the original joint solver. But it lost 15 formerly successful requests, made 28 wrong offers versus 12, and the shuffled control reached 95. Aggregate ties hid regressions. [Paired checks](mutual/audit.json)

The [checked version](../../forma/checked_pair.py) keeps the original 48 search slots and uses fresh incompatibilities to eliminate hypotheses before launching another constraint problem. On [32 other systems](confirmation/mutual/summary.json), both scored 91/128 with five wrong offers, 32 holds and 21 exact worlds. Every graph and observation trace matched. Summed elapsed time fell from 21.68 to 19.07 seconds, about 1.14×. Only 17 devices were faster. The short learned variant achieved 95 but introduced 11 new wrong offers. Retain the checked method as research only. [Audit](confirmation/mutual/audit.json)

## Reusing an idea when the interface changes

The [memory index](../../forma/analogical.py) stores previously learned graphs under possible action permutations and normalized display values. It gets no device identifier for lookup. A match must survive tests of representative edges and longer paths. All queries count. In the first [transfer test](transfer/mixed/summary.json), memory reached 96/96 on renamed systems versus 89 for cold reasoning. On edited systems it rejected every stale initial match but made 17 wrong proposals after fallback versus six for cold search. [Protocol](../../studies/TRANSFER_INTUITION.md)

The [repair experiment](../../forma/local_revision.py) asks which edge on the first failing path could have changed. It searches single-edge replacements consistent with the full ledger and challenges competing explanations. Multiple changes can require a full fallback. The [second transfer test](revision/mixed/summary.json) used the other 48 historical systems and 16 new systems. It is not a cold generalization benchmark.

| Group | Cold reasoning | Memory with repair |
|---|---:|---:|
| Renamed | 64/64 | 64/64 |
| One edited edge | 45/64 | 56/64 |
| Two edited edges | 56/64 | 61/64 |
| Entirely new | 60/64 | 60/64 |

Memory with repair solved 241/256 versus 225 in 7.92 versus 33.99 seconds. It lost no previously successful request and introduced no new wrong offer, but lost 28 individual forecasts while gaining others. Thirteen single-edit systems used a local repair. All double edits used fallback or fresh search. On entirely new systems it took 3.88 versus 3.66 seconds. The speedup belongs to reuse. [Protocol](../../studies/REVISION_INTUITION.md) · [Request-level audit](revision/mixed/audit.json) · [Audit](revision/mixed/audit.json)

## Application and verification

The [experimental session](../../forma/intuition_session.py) binds a learned graph to project, simulator revision, learner code and policy digest. It persists evidence in History, rebuilds its in-memory index on the first request after a restart, then reuses that index. It checks every proposed route through the actual simulator. The [SQLite demonstration](session.json) exercised both schema versions, refused a duplicate commit on an ordinary table, allowed it with uniqueness enforced, and revoked reuse on contradictory measurements. This is a supplied fixture. There is no measured gain in general coding intelligence.

All tests are local, synthetic and same-author. Separate processes enforce the scoring workflow, without an external evaluation service. Cold cohorts use new generation seeds and disjoint prefix fingerprints. The transfer studies intentionally reuse earlier mechanisms. Each acquisition is limited to 384 resets and 2,000 presses. The owner records measurements, checks fingerprints and freezes archives before invoking the grader. Solver orders are randomized. Times sum per-case worker elapsed times under parallel contention, not total time to run the studies. Model loading and offline training are excluded. Planning times use the median of three batches per graph. These are measurements on one machine. Equivalent results on a cohort are not a guarantee of preserved performance on every new task.

Run these from Forma to check the saved studies. The environment also needs scikit-learn to retrain the ensembles. Earlier dependencies include python-sat and NumPy.

~~~powershell
python -B -m studies.intuition_audit first
python -B -m studies.intuition_audit check
python -B -m studies.intuition_audit warm
python -B -m studies.intuition_audit transfer
python -B -c "from studies import revision_owner, intuition_audit; intuition_audit.compare(revision_owner,'mixed','guard')"
python -B -m studies.intuition_differential
python -B -m studies.intuition_smoke
python -B -m studies.intuition_view
~~~

[Initial protocol](../../studies/INTUITION.md) · [Confirmation](../../studies/GUARDED.md) · [Paired audit code](../../studies/intuition_audit.py). Earlier receipts stay frozen. Further tuning must use fresh systems for confirmation.
