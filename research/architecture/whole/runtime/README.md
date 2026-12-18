# From a remembered question to an observed consequence

14 December 2026 · [Design](../design.md) · [Earlier question](../../memory/handoff.json) · [Linked ledger](joined.json) · [Challenges](challenge.json) · [Timing](times.json)

**The earlier index reads banner.html.** On the captured Flaskr revision, appending an inert marker to that template changed the text on the index once. Removing the marker from the response gave back all the original bytes. The four other requests stayed the same. Appending it to alt.html had no effect on any of the five responses. All writes were in temporary copies. No website has been changed. The earlier recommendation, launch-only direction, unfinished design evaluation and separate save obligation survive in the ledger.

This resolves a *mechanical* question under the observed configuration. The language model did not understand the original wording by itself. A controlled, differently worded lookup over observed records produced the right file. Keep these achievements separate.

## Where the integrated design helped

The [procedure](protocol.md) continued the Chapter 3 checkpoint after all 2,403 later Chapter 4 events, with 27 current project inputs. It reproduced the earlier response, kept both alternatives and made 82 interventions in 37 controlled versions of the same application. [Cases](scenarios.md) · [Forecasts](proposals.json) · [Measurements](effects.json).

| Method for one proposed edit | Attempts | Correct unique file | Meets every check | Ineligible attempts |
|---|---:|---:|---:|---:|
| First name in the source | 37 | 13 | 7 | 30 |
| First available file | 33 | 25 | 13 | 20 |
| Random available file, expectation | 33 | 12.17 | 7.17 | 25.83 |
| Earlier stored file read | 1 | 1 | 1 | 0 |
| New observed read, one unique participant | 29 | 29 | 17 | 12 |
| Observed read with all independent checks before acceptance | 29 | 29 | 17 | 0 accepted in error |

The observed read is used to define “read”. The 29/29 on this column is circular if treated as a learned discovery. The useful independent check is the comparison of **responses to interventions**, run through Flaskr with observation disabled. The diagnostic study tried every possible leaf edit to find misses. Performance after testing the entire set cannot be compared to choosing one proposal without observation on cost. Under these controls, a new trace followed by a single proposal per eligible world found every one of the 17 feasible edits. The verification path rejected 12 other proposed edits. Four files were opened without emitting bytes, four markers were hidden in comments and four affected other requests. Four worlds had multiple participants and another four had none. The new trace also had no missing participant among the controlled leaf changes that affected the index.

This result supports a checkable distinction between dependency, visible effect and desired outcome. The template entry point, literal include grammar, roster, marker operation and acceptance criteria were supplied. The actual responses and file reads were measured. The visibility test covers document text outside suppressed elements, without measuring layout, painting, screen-reader semantics or appeal. Repeated observations use the same local platform and codebase. The experiment does not decide which design a person should like.

## Language, memory and uncertainty

The [compact program reader](../program/portable.json) occupies 1,874,168 bytes of numeric tensors. It runs without a training process. On all 8,421 development questions its first choice agreed with the independent top-program implementation. [Eight near ties](../program/portable-check.json) differed from batched decoding. Preserve the alternatives.

The [project transfer test](questions.md) gave **180/298 exact programs**, 201 matching answers on current records, and 257 references in eight proposals. Changing field positions changed zero top choices. The two original questions had no correct program in eight candidates. A controlled form naming the access column gave 37/37, a shorter equivalent wording gave 32/37, the negative question gave 0/37, and asking for the number present gave 0/37. A safe fit to the original question cannot be inferred. Even the test's negative meaning relies on the adapter's closed pair of states. A later unknown read is different from a known skipped read. [Results by wording](reader-results.json).

The [ledger replay](episode.py) used the explicit controlled lookup in each world. The compact model supplied its program and probabilities before the private intervention evidence was attached. It never received the expected program to do so. The separate answers to the original questions remain recorded. The [binding checker](bindings.py) recomputed conditions from the archived input and response bytes. Its results agreed with the original grading process. A decision about a past intervention could be recorded once in the private ledger. Every real permission remains absent.

## Integrity and cost

Each run appended 165 events to the same inherited history and reopened it five times. Four schedules produced identical decision references and head hashes. [Challenges](challenge.md) included missing and exchanged evidence, changes in every scope field, new contrary evidence, cancellation, altered stored bytes, lost authority after restoring a value and a fabricated favorable interpretation. All 120 graph races and one database race admitted exactly one writer. Another 37 completed results were deliberately discarded. The four propagation modes matched over 995 states. Active tracking evaluated 2,993 derived nodes against 3,010 for static propagation, 3,112 for dependency closure and 7,664 for full propagation. The extra savings against static tracking are small here.

| Journal schedule | p95 decision service | Whole replay | Peak process |
|---|---:|---:|---:|
| Active, serial | 182.5 ms | 17.22 s | 81.92 MiB |
| Full, serial | 157.9 ms | 15.61 s | 81.92 MiB |
| Dependency closure, serial | 148.8 ms | 13.96 s | 81.92 MiB |
| Active, three proposal workers | 188.4 ms | 16.18 s | 81.92 MiB |

These are single measurements with background experiments on the same host. The service time adds an individual reader call and its ordered journal updates. It excludes queue waiting, prior data collection, program loading and restarts. Bulk replay includes the five reopens. The active serial run's slowest reopen took 1.64 seconds. The buffered single-query reader had a separate [p95 of 10.19 ms](reader-cost.json) after 2.15 s of measured module and model setup. Physical observation cost another 10.59 s in the tracked renderer and 116.45 s for 595 control requests with setup. Physical checks ran before replay. No production latency, generalized speed advantage or end-to-end live authorization is established.

## Reproduction

Use the existing project virtual environment for ancestry.py, observe_world.py and effects.py. Use the local numerical Python environment for questions.py predict, questions.py score, bindings.py, episode.py and challenge.py. Files are pinned to this investigation. The original databases are opened read-only. The held observations and the joined SQLite copy stay in raw. Repeating episode.py verifies deterministic replay without replacing the original timings. The private jury can be rerun by challenge.py. Only new observations could justify porting the method to an unseen application. The original [gate](../../intent/contract.md) is unchanged.
