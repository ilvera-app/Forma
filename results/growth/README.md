# Growing Forma's mathematical language

15 December 2026 · [Try 22 verified derivations](inspect.html) · [Plan](../../PLAN.md)

**Decision.** Keep the experimental learner. The strongest evidence is that Forma can extract reusable hidden operations and recursively combine them. Most of the final gain came from a broader search designed by the researcher. Persistent learning has yet to earn its cost. No change was made to the production coding path.

## What was learned

[The interpreter](../../forma/growing_language.py) receives two incident bits per intermediary in a graph. It searches small commuting state transitions and infers their output bits. From 17 archived tasks left unanswered by all six prior arms, it recovered two. The other 15 remain unresolved. Each recovered rule passed 105 fresh graph checks at sizes 6 through 23 using a separate set-based implementation. These are new inputs to two known problems.

One table toggles on a simultaneous pair of edges. The other changes state twice and then stops changing. Those transition tables came from examples. On complete graphs including loops, parity changes between three and four vertices. In the previous Boolean relation language, every relation on such inputs depends only on whether the endpoints coincide, with the same two bits at every size from three up. Identity, transpose and pointwise operations preserve this property. Existential composition does too because every possible equality pattern among three vertices is available. The same holds for composition and iteration to a fixed point. Thus parity demonstrates a real expressivity gain for that language.

[The factor learner](../../forma/latent_algebra.py) received six binary rules through all four-symbol histograms of length up to 13, including the empty input. Each rule supplied 2,380 measurements. Histories with matching observed futures propose a shared state. Contradictions increase the depth of the comparisons. All six 30-state machines matched the teacher on every finite input. The learner recursively merged pairs of states, propagated each proposed equality through all continuations and found 37 distinct systems linked by 70 projections. No intermediate state or component labels were supplied.

A projection p is checked for every state q and symbol s by requiring p(T(q,s)) = U(p(q),s). The reverse construction follows simultaneous reachable states of two factors. A new readout is fitted from observations. The first example in the viewer combines 3 and 5 states into 15, then joins a 2-state factor to make 30. The saved projections reconstruct the whole transition table.

## Four successive studies

These are synthetic, locally authored tests. The owner generated new tasks and locked source hashes before collecting predictions. The learner process received measurements and prior learned tables. It received no target formulas, scoring feedback or labels for the hidden states. The processes share a filesystem and do not provide a security sandbox. Later designs used earlier failures as development evidence. No cohort is an externally curated benchmark.

**1 · [Recursive transfer](summary.json).** Each task supplied 160 distinct histograms of lengths 1 through 13. Exact scores require full equivalence including unbounded input lengths. The judge explores every reachable state pair. An independent [partition audit](audit.json) checked the first three studies and reconstructed the nested proofs.

| Method | New pairs /24 | New triples /24 | New weights /24 | Changed orders /24 |
|---|---:|---:|---:|---:|
| Whole learned tables | 5 | 0 | 0 | 0 |
| Factors and one combination round | 24 | 0 | 0 | 0 |
| Two combination rounds | 24 | 22 | 0 | 0 |
| Scratch with teacher's modular family supplied | 24 | 22 | 21 | 2 |

The recursive arm withheld 50 and made zero wrong predictions. All 22 successful triple derivations used two rounds. The privileged comparator made six errors. Its slower inference includes a different search implementation. The experiment establishes the value of composition in this library.

**2 · [Changing representations](transfer/summary.json).** A hand-designed search for reversible translations uses opposing labels to exclude state collisions. It learns the number of copies of an existing state space and the displacement when returning to it. Up to 12 extra observations can fill gaps. Online and active scratch both solved 120/120 reversible tasks and only 2/24 irreversible tasks. Each made 13 errors. Erasing information broke the cancellation assumption. Online consolidation was slower.

**3 · [Challenge and repair](revision/summary.json).** The learner challenged inferred equivalences, split states of the earlier irreversible graph discovery, reassigned symbol roles and tested joint representations. On 192 fresh cases, scratch solved 122 with 23 wrong. Checked scratch solved 122 with nine wrong. Static repair solved 138 with 14 wrong. Online repair solved 139 with 13 wrong and 40 holds. On the 120 reversible cases online median time fell to 11.3 ms from scratch's 37.1 ms, but total time rose to 5.72 s from 4.65 s. Across all cases online took 22.0 s against 9.68 s. All 24 unfamiliar loss cases were held.

**4 · [Expanded search](extension/summary.json) and [post-hoc control](extension/audit.json).** The next version lengthened reversible cycles up to eight states, allowed two information-losing factors and selected probes where candidates disagreed. These search rules and limits were programmed. The selected tables, assignments, state counts, projections and outputs were inferred. Both main arms had the same maximum of 12 extra probes per task. The third arm was run afterward on the identical frozen tasks with the extended search and initial learned vocabulary but no online retrieval or writes.

| Method | Exact /96 | Wrong | Held | Extra probes | Summed time |
|---|---:|---:|---:|---:|---:|
| Earlier adaptive | 44 | 9 | 43 | 666 | 17.52 s |
| Expanded, frozen | 88 | 7 | 1 | 1,152 | 31.29 s |
| Expanded, online | 89 | 6 | 1 | 1,152 | 52.57 s |

The expanded online learner solved 19/24 single losses, 23/24 double losses, 24/24 unfamiliar losses and 23/24 reversible remappings. It reused stored computations for 30 exact answers. The frozen control isolates a net gain of one answer. That is weak evidence for online improvement. Timings include the learner's query waits and updates, exclude offline curriculum construction, and vary with parallel load. Sessions reset every 12 tasks. No test score was used to update memory.

## Reciprocal reasoning

Two hidden machines exchange private bits and affect one another. Only terminal observations are visible. Each learner can spend up to 384 queries and 2,000 actions. Four later planning goals and 128 further forecasts per device stay outside acquisition. Exactness again means agreement on all finite inputs.

On [48 new devices](hidden/mutual/summary.json), refreshing feasible hidden shapes after contradictions improved plans from 108 to 126 of 192. A fallback using an unfactored state tree reached 133 but made 28 errors. Reject that fallback for now.

On [64 more devices](confirmation/mutual/summary.json), the [targeted learner](../../forma/probe_pair.py) found futures that distinguished predicted states and tested whether histories merged by the model actually shared those futures.

| Method | Exact devices | Plans /256 | Wrong | Held | Summed time |
|---|---:|---:|---:|---:|---:|
| Previous projected solver | 25 | 144 | 10 | 102 | 100.57 s |
| Refresh only | 26 | 155 | 15 | 86 | 138.91 s |
| Targeted probes | 37 | 156 | 8 | 92 | 132.51 s |
| Require ten checks | 34 | 139 | 5 | 112 | 129.80 s |

[Paired audit](confirmation/mutual/audit.json) found one lost exact model, ten lost successful plans and six newly wrong decisions under targeted probes. Wrong plans on skewed systems rose from five to seven. No universal safety gain. This solver uses a separate hand-designed acquisition strategy. The algebra learner did not invent the reciprocal solver.

## Verification and next gate

From the Forma directory run python -B -m studies.growth_audit and python -B -m studies.extension_audit grade. The owner modules growth_owner, expand_owner, revise_owner and extension_owner contain the protocols. Their before.json files pin builds. Preserve the sealed archives. Use fresh output directories for timed repetitions.

The representation assumes four commuting symbols and bounded state spaces. Order-sensitive software traces, unseen kinds of state loss, efficient consolidation and actual coding transfer remain open. Next compare against the same expanded search with a frozen library on independently sourced software histories, with equal evidence and total compute. Require a reproducible net benefit before connecting this to autonomous code changes.
