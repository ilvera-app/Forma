# Chapter 3 · Final memory prototype review

13 December 2026 · [Frozen acceptance plan](finish.md) · [Earlier failure](review.md) · [Runner](qualify.py) · [Replay output](qualification.txt) · [Chapter 4 input](handoff.json)

**Decision. The scoped development prototype passes.** Keep independent project transfer open. The handoff can support the next chapter's experiments with goals and preferences. It carries no authority to act.

## What changed

The [old regression](review.txt) added a second requester without a receipt. Both stores treated that person's save as supported. The [same test now withholds](regression0.txt). The legacy reader confines unscoped records to the original save and rechecks the supplied receipt adapter against the subject. That compatibility path is specific to the archived task.

[New observations](store.py) bind the claim name and full specification, including its subject, to a source, artifact hashes and versioned context. The caller must report changes to the context. The store preserves conflicting observations and requires a complete witness. Missing, disputed, misbound and outdated support cannot establish eligibility. Archived evidence remains readable after retirement. The producer still supplies the interpretation of measured fields. Hashes cannot establish the truth of a fabricated observation.

| Gate | Result |
|---|---|
| Ownership | [120 identities](ownership.txt) × two orders × two stores. 160 valid controls accepted, 160 wrong owners and 160 omitted owners withheld. Each run also withheld all six archived missing-actor selections. Competing records, stale writes, copied versions, split observations, branch isolation, rename, schema change, loss, repair, retirement and restart passed. |
| Prior behavior | [150 claim comparisons](regression1.txt) across five layouts. [120 previews and 72 group outcomes](consequences/regression3.txt) matched the saved full-render reference. [Concurrent and broken-input tests](consequences/regression2.txt) passed. [Recall re-audit](recall/regression4.txt) reproduced 42 known matches, six abstentions and zero wrong acceptances. |
| Connected read | [Reloadable database](connected.sqlite) and [reader](connected.py). A separate process recovered one snapshot with 27 managed inputs, five routes, two pending proposals with a common parent, a supported preview, a retired save, local history, a rejected cross-project example and an unfinished question. Loss of either the banner or the prior decision record blocked resumption. Restoring each restored the same answer. |
| Resume | A matching goal and brief with fresh permission and budget returned ready for review. Goal and brief changes retired the question. Missing permission or budget paused it. An obsolete head was refused. No action ran. |
| Scale | All 256 updated handoffs and their maps matched full replay. All 18 evicted reads and 18 forced checkpoint repairs matched their expected handoffs. Both sizes passed all three cost ceilings. |

## One decision from evidence to outcome

Open the [handoff](handoff.json). The index uses a preferred banner. Its first appearance changed the file dependency without changing the displayed page. Editing the fallback then had no effect. Editing the preferred file changed the result. The four historical heads are under `project_history`. The current HTML, reader and banner resolve by digest under `exact`. The preview claim remains separate from the archived save and both competing design proposals.

The prior episode comes from a supplied telemetry query against the saved invoice library. The reader retrieves an apparent match, then shows the recorded contradiction, 10 predicted versus 23 observed. This demonstrates availability of a rejected analogy alongside project memory. No evidence establishes its relevance to a banner decision. The system did not discover a useful analogy for Flaskr. This is a copied library snapshot, without ongoing synchronization or automatic promotion of project records to lifelong knowledge.

The research request, supplied save goal, banner investigation and example creative direction have distinct fields. No taste or emotional signal was learned. The prior chapter's actor selector remains advisory. Chapter 4 should start by determining which conditions a goal requires even when perception cannot supply the evidence.

## Cost and limits

[Measured run](measured.json) · [Repeat](combined_cost.json) · [Benchmark](combined_cost.py) · [Initial implementation](initial_cost.json)

The complete suite passed again. At 5,000 added paths, the repeat measured 2.82 ms median indexed and 23.24 ms full. A broad write took 2.06 seconds, confirming that slow writes deserve investigation before interactive deployment.

| Added path records | Indexed median / p95 / max ms | Full median / p95 / max ms | Reopen and first read ms | Peak MiB | Database bytes | Process read bytes |
|---|---|---|---:|---:|---:|---:|
| 1,000 | 3.22 / 4.46 / 5.10 | 16.50 / 21.69 / 24.16 | 20.85 | 29.36 | 1,536,000 | 54,875,511 |
| 5,000 | 4.29 / 6.97 / 11.73 | 32.16 / 46.75 / 60.54 | 62.25 | 43.50 | 4,730,880 | 240,302,499 |

At 5,000 records the measured local update median was 14.75 ms and the worst was 1,553 ms. Broad updates took 100.09 ms median and up to 1,744 ms. These stalls matter for interactive use. No write-latency guarantee was set. Median repair took 43.64 ms. The raw files include seed, open and all repeated timings as median, p95 and maximum. The initial implementation rebuilt older maps even for two fields. The final version reads those fields directly and groups each read in a database transaction.

The benchmark adds generated path metadata to the saved Flaskr history. It measures the cost of reading a fixed decision while surrounding history grows. The real page changes were checked separately. Both paths use the same interpretation and stored bytes. Full reconstruction uses the event log for each map. A copied database is prepared before each worker. Open times include index construction and first read, excluding interpreter startup. Windows process I/O includes both read modes, updates, validation and repairs. It does not isolate physical disk traffic. The change index remains resident. This is no demonstration of lifelong capacity or superiority over a coding model.

## Replay

From this directory on Windows with Python 3.12, psutil, Git and the existing Chapter 2 field environment, run `python -B qualify.py`. This replaces derived reports, the connected sample and handoff. The frozen inputs include the original request, archive, saved full render reference and cross-language episodes. The runner checks archived outputs, re-executes the ownership, interruption, tracker stress, connected and cost tests, and exits nonzero on failure. The original snapshots stay separate.
