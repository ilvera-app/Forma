# Which concepts influence each other?

15 December 2026 · [Inspect all 48 confirmation systems](inspect.html) · [Verification record](audit.json) · [Earlier coupling experiments](../coupling/README.md)

**Decision.** Keep the action-dependent relationship learner, the explicit uncertainty check and the replay loop. Give the next development cycle to finding useful interventions when some state is invisible. Leave the default coding solver unchanged. The strongest result depends on being able to inspect and reset every relevant input. The system fails much more often without that ability.

## What Forma had to learn

Suppose two measurements agree on every input a proposed rule uses, but one output changes after the same action. That rule is missing information. At least one of the inputs that differed must matter, assuming a deterministic world with complete state.

For each action and output, [the learner](../../forma/influence.py) maintains candidate parent sets. A set P survives a contradictory pair of configurations x and z only if P intersects the bits of x XOR z. This constraint can eliminate many explanations at once. Among surviving sets Forma prefers the smallest. Equally small explanations vote on which experiments to perform. A prediction with no example for that combination of parents is uncertain. The system can seek a pair differing on a single input to witness an edge directly. A measured witness is stronger than an inferred dependency.

We supplied the binary state representation, action interface, deterministic assumption, preference for small sets, hypothesis search, planning algorithm, affect equations and cost limits. Forma discovered the links, conditional effect tables, useful experiments and plans. These tests use eight observable bits and three controls. Enumerating possible input subsets and configurations grows exponentially. The approach is a small working research foundation. Scaling to real projects requires learning the right variables and using sparse local search.

## Five parts of the foundation

| Part | Working mechanism | Main limitation |
|---|---|---|
| Predictive knowledge | A revision-bound packet contains observations, an executable forecast, competing hypotheses or predictive state distinctions and a digest. | Different sensing interfaces still require different inference algorithms. |
| Relationships | Controlled changes identify directed input-to-effect links. The [hidden learner](../../forma/relational.py) tests whether the future of one observation helps distinguish states. | Hidden predictive relationships alone cannot prove causality. |
| Joint reasoning and subgoals | [Planning](../../forma/influence.py) works backward from acceptable outcomes to intermediate states. [Navigation](../../forma/navigation.py) selects reachable experiments by information per move. | Goals, sensor types and available actions remain supplied. |
| Emotion and uncertainty | Prediction misses and uncertainty update the existing Character. Curiosity changes the weight of novel combinations. Doubt and surprise change the weight of disagreement. | These are hand-designed control signals. Evidence for an independent benefit from affect is mixed. |
| Correction and memory | [Shared session](../../forma/predictive_session.py) uses the existing History, Scene, experience, calibration and evidence gates. It freezes a proposal, checks real responses, stores errors, blocks refuted knowledge and can refit when given a new budget. | Correction needs a revealing observation. The session is opt-in. The general code search, taste panel and this prototype do not share one training objective. |

The system distinguishes raw episodic records, inferred semantic relationships, a history of forecasts and their measured reliability, temporary attention state and pending questions. The agenda is recorded for review. New measurements and counterexamples actually constrain the next fit. No autonomous daemon, recursive weight updates or biological emotions are claimed.

## Why these mechanisms were tested

The [Tolman–Eichenbaum Machine](https://pubmed.ncbi.nlm.nih.gov/33181068/) is a computational account of generalizing relational structure across experiences. It motivated separating relationships from their present appearance. [Pfeiffer and Foster](https://www.nature.com/articles/nature12112) observed hippocampal sequences in rats biased toward routes to remembered goals. That motivated testing imagined paths before acting. A [human study of learning rates](https://www.sciencedirect.com/science/article/pii/S0896627314009118) distinguished contributions of surprise, uncertainty and reward. We therefore tested live priorities separately from fixed priorities. These papers motivate experiments. They do not validate this implementation or fully explain intelligence.

## Four evaluations, in order

These are new local synthetic systems designed by the same author as the prototype. They were evaluated with a separate learner process receiving numeric observations. Goals used for grading were withheld. Acquisition archives and implementation hashes were locked before scoring each cohort. Later designs used earlier findings. All cohorts are now exposed. This is procedural separation, without an external evaluator or security boundary. No benchmark feedback entered acquisition. Query and action costs were controlled, CPU time was not matched.

### 1 · Hidden state

[Protocol](../../studies/RELATIONS.md) · [Scores](hidden/summary.json)

On 80 new devices the environment returned only the final symbol after an action sequence. Every policy had at most 384 resets and 2,000 actions. A learned coordinate could supply context for splitting an ambiguous state. The original adaptive learner solved 155/320 goals with 28 wrong offers. The previous routing strategy solved 156 with four wrong. The new live learner solved 215 with 25 wrong and 80 holds. It learned exactly equivalent behavior on 34/80. Removing the context achieved the same 215 goals with 30 wrong. One-way coupling benefited, while two-way coupling regressed. Fixed priorities solved 221, ignoring the practice preference solved 229. This does not meet the adoption criterion.

### 2 · Controlled interventions

[Protocol](../../studies/INFLUENCE.md) · [Scores](interventions/summary.json)

On 80 other devices the learner could set any complete eight-bit input. Each policy paid for 96 of 768 possible action/configuration pairs. Starts for the eight scored requests per device were unmeasured across every policy. A new process packet after 48 queries retained the full evidence and affect state.

| Approach | Goals /640 | Exact worlds /80 | Wrong offers |
|---|---:|---:|---:|
| Same inference, random sampling | 241 | 0 | 362 |
| Active, fixed control weights | 478 | 45 | 155 |
| Active, no practice-goal focus | 474 | 46 | 158 |
| Active, live priorities | 486 | 46 | 145 |

The live strategy beat passive sampling on 66 devices, lost on two and tied on 12. Fixed priorities actually achieved one more fully accurate trajectory, 470 versus 469. Most of the gain is attributable to active acquisition. The live strategy solved 472/480 goals in the three less dense families and found 4,827 true links with 12 missed and zero false. On dense systems it managed 14/160 and made 137 wrong offers. A fixed number of observations was badly misallocated.

### 3 · Confirmation with adaptive effort

[Protocol](../../studies/DELIBERATION.md) · [Scores](adaptive/summary.json) · [Per-device results](adaptive/scores.json)

On 48 new mixed-rule systems the learner started at 96 measurements and [continued](../../forma/deliberation.py) in blocks of 24 until the smallest candidate rules had no unresolved forecasts and the latest 24 words were right, with a ceiling of 336. Passive acquisition received exactly the same per-system count. Both spent 9,216 transitions, an average of 192 of 768 per device.

| Measure | Passive | Adaptive |
|---|---:|---:|
| Correct joint goals | 236/384 | **381/384** |
| Every step predicted correctly and goal met | 211/384 | **379/384** |
| Entire transition table correct | 0/48 | **44/48** |
| Completely correct dependency graph | 33/48 | **44/48** |
| Correct transitions withheld across policies | 17,292/21,217 | **21,177/21,217** |
| Wrong offers / holds | 129 / 19 | **3 / 0** |

The initial checkpoint solved 171/384. Extra observations are part of the improvement. The matched passive comparison isolates the value of choosing observations. Adaptive acquisition won on 41 devices, tied on seven and lost on none. It correctly identified 4,452 of 4,457 effective directed links with zero false positives, measured by exhaustive one-bit flips on the frozen forecasts. 377 of the 380 plans that traversed at least one previously unmeasured transition succeeded. All 48 models passed the stability heuristic, including four incomplete models. Stability did not certify correctness.

### 4 · Reaching an experiment

[Protocol](../../studies/NAVIGATION.md) · [Scores](navigation/summary.json)

On 36 fresh devices, every movement, repeat and reset to zero cost one of 240 actions. All eight state bits remained visible. A walk solved 168/288, choosing the nearest unseen transition solved 210, and navigating to informative experiments solved 220. Active navigation won on 14 devices, lost on seven and tied on 15 against the nearest option. It made 61 wrong offers and held seven. It recovered the entire reachable dynamics on seven devices. Its highest-complexity group lost 41 to 42. The smaller gain and incomplete recovery place an important limit on the direct-control result.

## Post-score correction and application checks

[Replay receipts](replay.json) · [Test code](../../studies/relation_replay.py)

Five confirmation paths diverged on three systems. Two reached the goal by an unexpected route. Each case was recreated from its original evidence separately. The shared session blocked every divergent route and refused unsupported reuse on reopening. After another 24–48 observations every corrected model matched its entire device and passed replay after a further restart. Device 24 had passed all eight goals. The evaluator supplied a diagnostic counterexample for that silent failure after scoring. Its corrected model became exact and withheld the unreachable request. None of these corrections changes the benchmark.

The same session also ran the existing two-connection SQLite exercise in temporary databases. It learned once per revision from 1,800 reset histories, then handled three different requests per revision with zero further training and separate replay checks. On an ordinary table it withheld a retry without a read. With a uniqueness constraint, the retry passed. All seven offered routes passed. This is a familiar integration fixture with supplied requests and actions. It gives no evidence of improved general code synthesis.

## Verification and next gate

Run python -B -m studies.relation_audit from Forma. The [audit](../../studies/relation_audit.py) recomputes all four sets of scores, checks the archives and independently reconstructs confirmation forecasts, edges and routes with forward breadth-first search. Run python -B -m studies.relation_replay to repeat the integration checks. Run python -B -m studies.relation_view to rebuild the offline viewer. All original acquisition records are preserved.

Prioritize learning which variables are missing when a forecast fails. Compare explicit sensor access, naturally reachable views and hidden state on the same fresh underlying mechanisms. Require gains against the strongest earlier policy on bidirectional interactions and no increase in wrong offers under equal costs. Then validate with stateful software projects before promoting any change to the coding engine.
