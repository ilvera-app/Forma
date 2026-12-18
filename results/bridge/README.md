# Does connecting the reasoning cores improve software work?

**Yes for a specific job.** Forma can now use a trusted implementation to learn a small stateful predicate, produce executable Python, find a short input where a second implementation disagrees and verify a replacement. It cannot yet take an unfamiliar repository and infer what a feature should do. The decisive dependency in this study is access to correct behavior.

[Download the 40 regression cases](repairs.zip) · [One failing example](example/big5-00/test.json) · [Before](example/big5-00/before.py) · [After](example/big5-00/after.py) · [Replay](example/verify.py)

## What is actually unified?

The [learner](../../discovery/unified.py) receives a resettable experiment. Supply a history of actions and a measurement, then receive one bit. One model stores a graph of hidden states. Each state points to a computation over the measurement's coordinates. The previous temporal discrimination tree and the previous structural support estimator now participate in the same prediction.

1. On a failure, hold the measurement fixed and replay it after the representative history for the predicted state. If the results disagree, bisect the history and retain a follow-up that exposes the missing state distinction.
2. If the representative also fails, reconsider what is being measured. Contrast inputs one coordinate apart to prove influence. When simple coordinates are inadequate, the learner can split partial assignments by their future completions, creating a layered binary decision diagram.
3. [Rule reuse](../../discovery/transfer_rules.py) separates a learned computation from its input positions. The learner keeps alternative assignments consistent with the observations and chooses measurements that divide their predictions. An assignment can be revoked. It considers sorted subsets, so arbitrary reorderings are still a limitation.
4. [Adaptive selection](../../discovery/adaptive_bridge.py) adds another option when the measurement alphabet is small enough to inventory. Several states can share a response table while retaining different futures. The system finds distinguishing inputs and shortest follow-up sequences on its current model, then tests other incoming paths. Constant and interpolated laws are provisional hypotheses.
5. [Code generation and planning](../../discovery/bridge.py) can export the transition graph and output rules as a standalone Python function, or find the shortest action path meeting several simultaneous requirements.

The learner chooses particular coordinates, rules, assignments, experiments and state distinctions. We supplied the candidate representation families, selection heuristics, Boolean output, four controls, reset operation, simple code template and verification interface. No new mathematical language was invented. The winning controlled arm achieved its score through wider local tables and reuse. It never needed to enter the decision diagram fallback in those 144 cases.

This is an experimental integration of the learning mechanisms. The existing editor, long-term memory controller, English interpretation, taste, and earlier goal-learning system are not wired into this loop. Each new task starts empty. Reuse here is between situations in that task.

## Controlled comparison

[Protocol](trial.json) · [Prediction hashes](lock.json) · [Scores](scores.json) · [Paired uncertainty](paired.json)

Six varying families cover queue transformations, random conditional policies, parity windows, thresholds, rare conjunctions and conditional selection. Each receives 24 new seeds. A separate worker gets answers through a query pipe. Each arm receives 1,200 calls per case, including 96 checks after fitting. A call resets the device, executes a variable-length action word and reads one of 4,096 possible measurements. Cost in actions differs. The main arm used 1,151,664 actions and reads versus 1,069,514 for its no-reuse comparison. No time advantage is claimed.

The learner withholds a proposal if it finds an inconsistency, fails a final check or never sees output variation. Independent grading checks all 4,096 measurements for every reachable pair of target and learned states. This establishes equivalence on all finite input histories for these deterministic interfaces. The learner does not receive this proof while fitting.

| Approach | Correct proposals / 144 | Wrong proposals | Withheld |
|---|---:|---:|---:|
| Last action and structural features | 0 | 0 | 144 |
| Temporal states and nearest measurement | 0 | 0 | 144 |
| Temporal states with decision diagrams | 43 | 6 | 95 |
| Combined with four-coordinate limit before expansion | 48 | 17 | 79 |
| Wider rules without reuse | 62 | 15 | 67 |
| Reuse with a fixed initial sensor panel | 69 | 13 | 62 |
| Reuse without balanced binding votes | 101 | 17 | 26 |
| **Joint learning and active rule reuse** | **114** | **8** | **22** |

The single-mechanism controls are intentionally incomplete. The more informative comparisons are the last four. The 101-case control still tests disagreements and uses a separating input if a random one fails. Voting added 13 correct proposals. Paired bootstrap across seed groups gives a 95% interval of +3.5 to +14.6 percentage points. At equal query count the larger effect comes from reusing rules, +36.1 points over wider rules alone.

The planner issued 724 globally shortest correct plans across 864 goals. One issued plan failed. Five of eight wrong functions came from rare conjunctions. The two negative controls expose another limitation. All 24 single rare-trigger cases and all 24 genuinely constant controls were withheld. The gate cannot reliably distinguish these cases.

## Software check and redesign

The task is to write a Python function that predicts whether the next byte will cause a streaming decoder to emit the Unicode replacement character. Each configuration has four fixed byte values for prior history and all 256 possible next bytes. The emitter supplies a function skeleton. The learner obtains answers by calling Python's decoder with replacement enabled, without a final flush. It sees neither the decoder's internal state nor its source. Its code contains only a learned state machine and output rules. It does not import a codec.

The evaluator executes the actual generated code. It enumerates reachable pairs of decoder state and generated program state, checking every next byte. It uses the runtime's saved decoder state for enumeration, which is an assumption of this verification. This is a local holdout using the same runtime as the reference. It is not an external benchmark or a proof for other alphabets, decoder versions or whole strings.

In the [first 96 cases](software/scores.json), the original reuse strategy issued 52 correct and 25 incorrect functions. A simpler per-state table issued 78 correct and zero incorrect. The initial strategy spent effort rediscovering output behavior. The revised strategy permits shared output laws, while keeping temporal states separate. That change was informed by the first trial. The first six encodings are development families.

| Fresh cases | Strategy | Correctly issued | Wrongly issued | Withheld | Exact including withheld |
|---|---|---:|---:|---:|---:|
| Stratified bytes | Original reuse | 86 | 28 | 30 | 98 |
| Stratified bytes | Per-state table | 111 | 0 | 33 | 123 |
| Stratified bytes | Adaptive without sharing | 115 | 1 | 28 | 127 |
| Stratified bytes | Adaptive | **132** | **0** | **12** | **144** |
| Uniform random bytes | Per-state table | 118 | 2 | 24 | 136 |
| Uniform random bytes | Adaptive | **125** | **0** | **19** | **143** |

[Fresh scores](software/fresh/scores.json) · [Distribution shift](software/fresh/shift/scores.json)

Both fresh trials used 16 configurations per encoding and 1,200 reference calls per configuration. The stratified sample uses one digit and three upper-range bytes. The uniform trial samples any four distinct bytes. On the first fresh trial, 16 of the 21 additional correct releases over the table baseline came from GB18030, a known difficult family. Across the three newly added encodings the gain was two, 36 versus 34 out of 48. The result supports adaptive selection for these interfaces. It does not establish a general advantage across software.

## End-to-end maintenance test

[Protocol](software/fresh/maintenance/protocol.json) · [Results and reproducers](software/fresh/maintenance/scores.json) · [Runner](../../discovery/regression.py)

The earlier generator produced 108 fresh candidates, including cases its own checks withheld. No artificial faults were injected. The new learner had 1,200 reference observations on each configuration and an independent search seed. The two executable models were compared by breadth-first search, without consulting the reference during that comparison. Predictions were locked before final scoring.

- 40 earlier candidates were incorrect, including 29 of 85 that the old gate would have released.
- All 40 received a shortest failing history and an equivalent full replacement. None of the 68 correct candidates was accused.
- Random differential testing found 32 faults at 1,200 calls. Comparing the old implementation directly with the new learner's own paid observations already exposed all 40. Only three of the selected shortest witnesses were new inputs outside that log.

This is replacement from a trusted oracle, not editing an unfamiliar codebase. The old candidates share the generator family. No claim is made about independently authored repository bugs. The exported archive includes all 40 before/after programs, the tests, all 108 outcomes and a standard-library replay script. Run **python verify.py** after extracting. It checks the demonstrated regression for each pair. The exhaustive grade is separate.

In [the included Big5 example](example/big5-00/test.json), the history byte EA followed by 7F causes a replacement character. The earlier function predicted zero, the new one predicts one, and Python confirms one. The history is passed as index 1 into the supplied alphabet.

## Next decision

Keep this component for learning from observable behavior. Stop adding decoder families. The next test should cover naturally authored repository changes with no working reference implementation available to the learner. Give it only the original project, an issue and available project tests. Require it to infer a check, make a localized edit, preserve unrelated behavior and pass independent hidden tests. Compare with direct existing-test repair at the same execution budget. Count every unsupported project and withheld patch in the denominator. The [earlier issue trial](../intervention/fresh/scores.json) remains at zero confirmed cases in 160. Nothing in this study changes that result.

## Recheck from the Forma folder

    python -B -m discovery.bridge_trial grade
    python -B -m discovery.software_bridge grade
    python -B -m discovery.recheck_bridge grade
    python -B -m discovery.shift_bridge grade
    python -B -m discovery.regression grade
    python -B -m discovery.export_bridge

The local state/bridge packets are required for grading. Protocol files record hashes and seeds. These internal studies share an author and process-level access to the filesystem. The software comparisons use reference callbacks and a separate grading pass. No secure external evaluation service was used.
