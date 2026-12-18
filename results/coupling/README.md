# When can Forma reason with knowledge it has already learned?

15 December 2026 · [Runtime trace](trace.json) · [Restart and contradiction test](restart.json) · [Final scores](routing/summary.json) · [Integrity audit](audit.json)

**Decision.** Keep predictive knowledge as a working prototype. Keep the existing coding engine unchanged. The next problem is deciding when a proposed decomposition has already consumed too much evidence. A longer training run would not answer that question.

## What is actually connected

The general [Engineer](../../forma/engine.py) uses project attention, request interpretation, previous procedures and independent checks. It also computes affect and retrieves similar episodes. In this path the retrieved neighbors are recorded in focus and the scene. The procedure library can change which proposals compete. The default settings deliberately replace the affect-driven attempt limit, exploration, verification, innovation and attention with fixed values after an earlier comparison favored a fixed cap. Reflection still runs.

On the ferry request the normal and muted runs both evaluated 240 candidates. Turning on experimental signals gave 169 with signals and 120 muted. All four held the change, with zero observations reported. A second normal episode found one earlier neighbor instead of zero. This single intervention shows what can change, with no evidence of improved code. The formula solver [carry](../../forma/carry.py) proposed a multiplication equivalent on an isolated three-example problem. The trace saw no calls to the main engineer, affect, taste, Scene or dynamics there. These are separate entry points and different inputs. Their scores cannot be compared as a controlled contest.

The [earlier process preview](../../forma/process.py) already ties measured dynamics to planning, reflection and history. It deliberately keeps the requested task out of acquisition. The default code solver does not run that experience loop. In the [earlier code study](../carry/README.md), at eight observations only 11 of 121 tasks had a passing candidate available to retention. Better ranking alone cannot select an absent program. That evidence does not distinguish failure of search from a missing representation.

## What changed

The [knowledge session](../../forma/knowledge_session.py) binds a predictive machine, actual reset observations, inferred coordinates, a response to surprise and a reliability record to a project, revision and interface. The planner can read this machine after closing and reopening the database. Goals and predictions enter the existing Scene. Only replay measurements satisfy its obligations. Failed predictions enter the next evidence set. Reuse is withheld while that set contradicts the model. A different revision starts separately. This is a callable research path for isolated devices, with no production writes or implicit authorization.

In the restart demonstration, 300 training queries produced a plan of five moves. A new goal after reopening produced a different four-move plan with zero learning queries and seven replay calls. An unobserved exception after 27 resets contradicted a prediction. Forma withheld that plan despite achieving the final requested effect, and withheld the next attempt without replay. The remaining counterexample still requires repair. A new revision required fresh learning. This test demonstrates reuse and withdrawal. It does not show automatic recovery from every contradiction. The demonstration uses the inferred-coordinate learner. The final routing policy is a separate experiment.

## The mathematics that survived

Let h be a sequence of actions, t a future experiment and y an observed outcome. Two histories can be merged provisionally when every tested continuation gives the same y(h+t). A disagreement creates a new distinction. The [local learner](../../forma/contextual.py) asks a distinguishing question only in the part of its decision tree where the prior merge failed. The [coordinator](../../forma/coordination.py) can combine smaller learned predictors into a joint state or spend the remaining observations on a single model. Both approaches learn transitions from effects.

For an arbitrary four-symbol display, there are three balanced binary partitions up to sign. [Coordinate discovery](../../forma/coordinates.py) ranks each partition by how many different response rows it produces across observed prefixes and one-step continuations. It picks two cheap coordinates forming an invertible code. This is an explicit simplicity bias. Ease of prediction on short histories does not guarantee independent mechanisms. The [routing trial](../../forma/routing.py) reserves up to a third of its reset allowance for fitting separate models, then reuses the evidence for joint learning if necessary. The threshold is hand-set. No family label is available to it.

If two devices agree on every query actually made, the learner has the same evidence in both. A different preferred outcome or stronger curiosity cannot identify which one it faces without a distinguishing measurement or additional assumptions. In the first study, sampled accuracy on delayed effects reached 3,068/3,072 while only 6/24 live models were behaviorally exact. The grader can find disagreement by traversing pairs of reachable reference and forecast states. The student cannot use this check against an unknown device.

## Four tests in order

These are local, same-author synthetic tests. Later prototypes were designed after seeing earlier failures. Every cohort is now exposed. Models and training observations were frozen before scoring each cohort. No held-out scores entered learning. Devices have three actions and four visible symbols. Each request asks for a current effect and a consequence after a short probe from a new history. All four requests per device were achievable within five actions. Each device also received 128 unseen longer forecast tests. Missing models count as failures. A known contradiction prevents proposals. A plan must follow its predicted branches and satisfy both conditions on the reference.

1. [Initial test](../../studies/COUPLING.md) · [Scores](summary.json). At 384 observations on 72 devices the single model solved 123/288 goals, separate models 175, practice-goal priorities 176, and live affect 171. Live priorities changed all 72 acquisition traces compared with fixed goal priorities. On independent devices the live model solved 96/96, on interacting devices 0/96. Collapsing its states to the last visible symbol left 2/288 solves overall. The live checkpoint rose from 46 at 96 observations to 171 at 384, versus 159 with 288 fresh observations. That last comparison includes 96 earlier measurements and cannot isolate a benefit from persistent training.
2. [Switching](../../studies/COORDINATION.md) · [Scores](transfer/summary.json). There were 72 new devices plus 24 paired recodings. At 384 resets the original adaptive learner solved 209/384, the local tree 212, permanent separation 217, switching 279, and live switching 271. Switching spent 255,193 button presses versus 195,753 for the original. At 768 resets the two fixed policies reached 369 and 340 respectively. Even with the true world supplied, solving one clause then the next achieved 167/384 versus 384/384 with joint planning. One device lacked four nontrivial tasks on the original seed. After freezing the models the [grader](../../studies/coordination_grade.py) retried goal seeds until all four were reachable and nontrivial, skipping 947 batches on device 65. All devices remained in the study.
3. [Reversible recoding](../../studies/COORDINATES.md) · [Scores](basis/summary.json). On 36 new devices, each shown twice, impose both 384 resets and 2,000 actions. Fixed coordinates fell from 94/144 goals to 69 after permutation. Inferred coordinates kept the same queries and 85/144 in either presentation. The original learner also remained invariant at 83. Inferred coordinates solved 72/72 independent goals but only 13/72 coupled ones against 40/72 for the original. Missing predictors hurt long-range forecast coverage.
4. [Conditional routing](../../studies/ROUTING.md) · [Device records](routing/scores.json). On another 48 devices with permuted displays and the same two caps, the comparison below uses one presentation per device. The trial changes both routing and exploration. It does not isolate a causal effect of the routing threshold. CPU time was not matched.

| Policy | Exact devices /48 | Independent goals /96 | Interacting goals /96 | Correct /192 | Wrong proposals | Held | Button presses |
|---|---:|---:|---:|---:|---:|---:|---:|
| Original adaptive learner | 14 | 35 | 41 | 76 | 12 | 104 | 95,608 |
| Inferred coordinates | 22 | 86 | 12 | 98 | 5 | 89 | 95,837 |
| Conditional routing | 25 | 82 | 24 | 106 | 2 | 84 | 95,840 |

Routing scored more goals on 12 devices, fewer on 6 and tied on 30 compared with the original. It switched to joint reasoning on all 24 interacting devices and five independent ones. Detecting difficulty was insufficient. A plausible explanation is the cost and order of measurements before switching. Both need a direct experiment. The 192 goals share 48 devices and are not independent samples. Two incorrect offers remain, so this is unsuitable for unattended use.

### Did the trial simply use too much budget?

An initial [fixed-prefix replay](routing/posthoc.json) reconstructed 18 of 24 switches. The trial does not always use exactly 128 queries. A [second diagnostic](../../studies/routing_switch_cost.py) measured the actual switch point and reproduced every original record on all 24 interacting devices. Giving the joint learner its full allowance **in addition** to the earlier trial observations raised its score from 24 to 31, still below the original learner's 41. This used 13,675 additional allowed button presses across the cohort. [Post-score results](routing/switch-cost.json) earn no benchmark credit. Extra budget helped only partially. The inherited observations can change what the learner asks next and how it groups states. Test that mechanism directly before assuming memory is beneficial.

## Five questions

| Capability | What the tests establish | Remaining gap |
|---|---|---|
| New mathematical representations | Counterexamples split history classes. Short experiments select reversible sensor coordinates. | The candidate family is supplied and tiny. |
| Intermediate objectives | Shortest plans use latent intermediate states to satisfy a supplied goal. | No autonomous discovery of durable subgoals has been demonstrated. |
| Algorithmic decomposition | Shared planning preserves interacting constraints. Independent predictors sometimes compose successfully. | Discover causal dependencies early enough to avoid paying twice. |
| New computational structures | The learned state count and transition graph vary by experience. | No invention beyond deterministic finite machines or the supplied actions. |
| Predictive understanding | Exhaustive equivalence on 25/48 final devices, plus 5,311/6,144 unseen forecasts. | Hidden delayed effects, errors under coupling and unsupported confidence remain. |

## Next decision and reproduction

Keep this as a diagnostic alongside code. Compare early stopping and a joint-first policy with a shared measurement stream on unseen interacting systems. Require gains on both families with no increase in wrong offers at equal resets, action count and runtime. Then test the same learner on stateful software such as save, retry and undo with hidden revisions. Keep real project change tests as the release gate. Human intent, taste and open-ended programming were not evaluated here.

From the Forma directory, run the following to verify saved results and reproduce the temporary database demonstration.

~~~powershell
python -B -m studies.coupling_audit
python -B -m studies.knowledge_restart
~~~

[Audit code](../../studies/coupling_audit.py) checks all four acquisition manifests and recomputes final-cohort cost, labels, predictions, equivalence and plan outcomes. To regenerate, run studies.coupling, studies.coordination, studies.coordinates and studies.routing as Python modules with shard arguments 0 through 3 in turn. Then use grade for each module except studies.coordination, which uses python -B -m studies.coordination_grade. The local artifacts reject different results under an existing name. The [ferry trace](../../studies/coupling_trace.py) is separate.
