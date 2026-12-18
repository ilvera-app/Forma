# Learning hidden state by testing possible futures

[Try the decoder demonstration](demo.html) · [Research API](../../discovery/sequence_mind.py) · [Previous sensor study](../reasoning/README.md)

## Decision

Keep a history distinction when an executable follow-up can demonstrate its effect. Use variable binding to prioritize related experiments, keep direct exploration available, and compile a shortcut only when every model state agrees. The strongest result is learning a hidden state representation from terminal observations. The main failure is discovering a rare event without a lead.

This is a new temporal component alongside the earlier simultaneous sensor model. The two do not automatically select one another or share a trained representation. It is separate from the editor.

## How a concept is formed

The learner has four opaque actions, a reset and an integer sensor observed only at the end of a chosen sequence. It initially treats histories with the same reading alike. When a prediction fails, it substitutes its proposed representative for progressively longer prefixes. Bisection finds one replacement that changes the result. The remaining actions become an experiment that separates two histories previously assigned to one state. The tree recursively uses these experiments to identify the state behind a history. A transition table then predicts long sequences.

For instance, an empty UTF-8 stream and a stream ending in the byte CE both show zero characters. The same next byte 45 emits one character in the first case and two in the second. A model remembering only the visible count cannot predict both. The five states in the demonstration are copied from the online software test, seed index zero. A Node TextDecoder check exercised all 4,096 length-six continuations from both starts.

The method draws on established active automata learning, including [Isberner and Steffen on counterexample analysis](https://proceedings.mlr.press/v34/isberner14a.pdf). We supplied deterministic finite states, experimental reset, a discrimination tree, bisection, sequence composition, pattern generalization and a shortest-path planner. The learner discovers actual distinctions, transitions, useful tests and variable positions. It does not invent an unrestricted new mathematics.

## Main trial

[Protocol](trial.json) · [Locked predictions](lock.json) · [Scores and shortest counterexamples](results.json) · [Implementation](../../discovery/time_trial.py)

Each arm runs 1,200 distinct reset queries per episode. The final sensor is the only answer. A long word can cost more to execute than a short one. The 6,000-action column compares snapshots at matched cumulative action cost. The grader checks every reachable pair of predicted and actual states, starting from reset, after records are locked. If their readings always agree, all finite continuations agree for this interface. The learner never receives the grader's counterexamples.

| Ordinary episodes | Exact at 1,200 queries | Exact at 6,000 actions |
|---|---:|---:|
| Counter | 140/192 | 82/192 |
| Buffer | 184/192 | 112/192 |
| Coupled counters | 192/192 | 147/192 |
| Random finite process | 192/192 | 171/192 |
| UTF-8 incremental decoder | 192/192 | 192/192 |
| Total | 900/960 | 704/960 |

Some configurations repeat. Keeping the first occurrence of each identical serialized target graph gives 573/629. Distinct graphs can still describe equivalent behavior. The same engine starting cold scored 879/960, replay 899/960 and simple single edits 902/960. This is weak evidence for a general transfer advantage. The learned arm produced 12,582 splits on ordinary episodes. Every recorded pair was checked for matching immediate outputs and differing outputs under the recorded experiment. The longest such experiment was 32 actions, with no claim it was minimal.

The planner visited requested sensor values in sequence on 2,876/2,880 ordinary goals, including 2,871 shortest paths. But 52 of the 60 incorrect final models matched every paid observation. A successful plan and a clean log can both conceal a wrong model.

### Transferring a rare exception

The rare family has a seven-action trigger. In each block of four episodes, the first one or two provide a noisy trace ending at a fault. Subsequent episodes change one or two positions without providing traces. An example still costs a query. The policy remembers experiments and shortest routes to observed outputs, identifies varying positions in successful routes, and tries new assignments.

On the 96 unseeded two-position cases, learned search reconstructed 95 by 180 probes. Enumerating all nearby words within two edits solved one at that point. Both solved all 96 by 1,200. Across both rare families, broad search eventually beat the learned method 240 to 228. Old proposals crowded out useful current variants. The main benefit was earlier discovery in a recurring family.

### Follow-up on shared variables

[Fresh trial](relations/results.json) · [Matched control](relations/control.json)

Triggers now have 8–14 actions and two to four changing positions. Two incident reports precede two unreported variants per block. A new search groups positions that changed together and varies them as one before trying independent alternatives. At 400 queries it reconstructed 111/128 coupled cases. A post-hoc control using the same two paths and the same candidate limit without binding solved 89/128. For independently varying positions the counts were 88 and 80. Both methods reached 128/128 in both related groups at 1,200. Correlated observations prioritize a hypothesis. They do not prove a shared physical cause.

**Negative controls.** All methods scored 0/128 with unrelated triggers and 0/256 without an initial lead. With a terminal-only signal, a length-14 suffix has over 268 million possibilities, and one negative query of sufficient length can eliminate just one candidate for that length. The setup gives no partial progress signal.

## Real software check

[Direct Python runtime trial](software/results.json) · [Grader](../../discovery/codec_trial.py)

The combined API learned 144/144 configurations across UTF-8, UTF-16 little endian, GB18030, Shift JIS, Big5 and EUC-JP. Cold start reached 143/144. Each interface has four selected byte values. The observation is the count of characters emitted by the final byte with replacement enabled and no final flush. This tests neither full decoding nor understanding language. The learner called reset Python decoders for 345,600 queries across both arms. The separate grader enumerated the same runtime's reachable states using saved decoder state, replayed every query and checked all future words. Both arms found all 348 shortest feasible plans and proposed none for the 84 unreachable goals. The runtime and enumeration share one underlying codec implementation.

## Turning reasoning into faster execution

[First compression](speed.json) · [First reverse compiler](reverse-speed.json) · [Bounded comparison](bounded-speed.json)

Repeated action pairs became nested programs, each checked from every start state. This reduced the symbolic plan size by 44%, yet Python encoding overhead made execution slower. The next compiler worked backward from the final action and stopped only if all possible starting states converged to one endpoint. Otherwise it used forward jumps. Its original training and setup cost was high.

On a separate 42-model timing subset, each stream had 512 actions. The values below sum per-model medians over five repeats, including conversion of each input but excluding table creation. There were 16,128 held-out inputs per workload. The fixed four-action reverse table and forward fallback are the default in SequenceMind. The public wrapper adds input checks and supports variable lengths. Timings refer to the benchmark kernels.

| Endpoint calculation | Plan sequences | Random sequences |
|---|---:|---:|
| Direct state traversal | 219.2 ms | 214.1 ms |
| Fixed forward jumps | 121.8 ms | 122.2 ms |
| Trained reverse table with jumps | 87.9 ms | 51.7 ms |
| Fixed reverse table with jumps | 81.3 ms | 46.7 ms |

Setup for all 42 models was 21.0 ms for forward jumps plus 9.0 ms for fixed reverse or 12.9 ms for trained reverse. Every tested endpoint matched direct traversal. The shortcut preserves the inferred model's errors. This measures endpoint execution only, not the total learning loop.

## Verification and next gate

All experiments are local internal holdouts. Seeds and code hashes are saved in the trial files. The second rare-event trial followed the discovery of failures on the first. Its matched control is exploratory. The speed and software tests use later variants. Existing state packets are required for grading.

    python -B -m discovery.time_trial grade
    python -B -m discovery.relation_trial grade
    python -B -m discovery.codec_trial grade
    python -B -m discovery.unbound
    python -B -m discovery.fast

The next gate is to choose between additional observations, competing explanations and abstention when two models still fit the evidence. Test whether Forma can discover which measurement reveals a hidden exception at a fixed total cost, using unseen interfaces with decoy sensors. Include a genuinely unobservable group where the correct answer is uncertainty. Retain the current terminal-only failure as a control.
