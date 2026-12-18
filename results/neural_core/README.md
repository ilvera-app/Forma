# Can a shared nonlinguistic model learn consequences, intent and its limits?

**Decision.** Keep the learned conditional representation and experiment with verified planning. Keep online weight changes out of the default path. The current model predicts well enough to rank some experiments, but it is unreliable at preserving every constraint. No real repository repair is claimed.

The [final checkpoint](../../state/neural_core/joint-2200.pt) has 13,004 parameters and occupies 60,245 bytes in PyTorch format. The [runtime](../../discovery/neural_mind.py) is a research component alongside the existing editor. From Forma or the extracted demo folder, run **python -B -m discovery.concept_demo**. Append a sequence index from 0 to 127 to inspect another run. CPU Python, NumPy and PyTorch suffice for the demo. The full evaluation also uses scikit-learn.

## What was learned

Each observation is a triple (x, z, r). Vector x contains properties of an action or a state and action. Vector z describes its effects. Vector r records two judgments, whether the outcome achieves the purpose and whether it preserves a requirement. The learner receives neither words nor task identities. A judgment must be observed in some form. The model cannot infer an arbitrary person's goals from dynamics alone.

The same conditional predictor is reused for each output channel. For evidence D it builds a query-independent representation C and evaluates a new input q.

    C = encodeθ(D)
    Pθ(y = 1 | q, D) = sigmoid(readθ(C, q))

The encoder measures centered associations between inputs and observed outcomes, correlations among inputs, and how pairs of inputs interact with an outcome. A neural network maps these summaries to six learned ways of measuring similarity. Each uses different weights on the inputs. The cache holds transformed observations, learned projections and a context vector. It still includes evidence from individual observations. Its size increases with the evidence count.

For a new action the model constructs three views using one set of parameters.

    predicted effects = fθ(action | observed actions → effects)
    planned judgment = fθ(predicted effects | observed effects → judgments)
    direct judgment = fθ(action | observed actions → judgments)

A learned gate blends the latter two in logit space. The end-to-end objective combines loss on real effects, preferences given true effects, the direct and blended judgments, auxiliary prediction tasks and a head predicting whether both judgment signs are right. The teacher provides observed consequences. The model never treats a confident prediction as a true outcome. The training simulator supplies labels, including preference labels. We chose the observation format, objective, heads, losses, planning algorithm and the types of training problems. The learned coordinates are operational representations. No general human-like conceptual understanding has been established.

There are two important approximations. The observation channels are modeled separately. The planner passes marginal means forward and multiplies probabilities to rank actions. It loses correlations between outputs and can imagine states that cannot occur. Simulating the full joint distribution is a priority for the next design.

## Training and checks

| Stage | Training experience | CPU training time | What changed |
|---|---:|---:|---|
| First network | 1,152,000 generated rule tasks | 111 s | Repeated messages between observations and input coordinates |
| Cached network | 576,000 new rule tasks with 6 labels each | 77 s | Compute a relational representation once and reuse it |
| Joint training | 22,000 generated worlds plus auxiliary tasks | 86 s | Fine-tune the cached network for effects, goals and reliability together |

The first and cached networks were trained separately, with unequal labels per task. The final model descends from the cached network. Timing excludes setup. A separate no-message control received the same data as the first model. [Training records](train3.json) · [Control](train0.json) · [Cached training](fast.json) · [Joint objective](../../discovery/concept_joint.py) · [Joint log](joint.json)

**Representation checks.** Reordering evidence and permuting input and effect coordinates together changed the final goal logits by less than 0.000002 in the test. Shuffling which effects followed which action reduced circuit bit accuracy from 82.0% to 49.4%. In a separate three-input majority test, the three highest average attention weights recovered all three relevant inputs in 207/256 tasks. These probes test particular properties. Attention alone is not proof of causal reasoning. [Checks and timing](speed.json)

## Choosing actions

The [final test](joint_eval/scores.json) used fresh seeds after designing the joint loss. Each episode supplies 32 observed interventions with their judgments. The model chooses one of 32 previously unseen actions. The grader checks that both requirements hold. No outcomes for those actions were available to the policy. There are 256 episodes per family. The random negative control is reported separately.

| Method | Both requirements satisfied / 1,024 |
|---|---:|
| Direct action to judgment | 619 (60.4%) |
| Linear two-stage | 568 (55.5%) |
| Polynomial kernel two-stage | 668 (65.2%) |
| Previous cached neural model | 680 (66.4%) |
| Jointly trained model, effects path alone | 716 (69.9%) |
| Jointly trained model, blended | 717 (70.0%) |

The most useful component was modeling consequences. The improvement over direct prediction was 9.6 percentage points, paired 95% bootstrap interval 6.6–12.5. The extra blending gate added one success and its interval includes zero. Prior architecture results informed this design. These are local holdouts from related generated families, not external replications.

The final model succeeded 492 times with 8 observations, 584 with 16 and 717 with 32. By family it reached 203/256 on spatial neighborhoods, 197/256 on circuits, 196/256 on routing and 121/256 on arithmetic carries. It only recovered all eight arithmetic effects together in 4.2% of predictions. On unstructured random effects it solved 61/256, around chance.

**Limits of confidence.** At a confidence threshold of 0.8 the model would have issued 229 of the 1,024 choices. Of those, 34 were wrong. On arithmetic, 6 of 10 high-confidence choices failed. It issued none on the random control. This threshold is insufficient to authorize changes.

## Experience and time

In a [first online test](choice/scores.json), gradient updates from earlier observed transitions achieved 186/288 structured goals versus 195/288 for unchanged weights. Recent-only updates achieved 191/288. That experiment used the first network. The final prototype adapts its evidence instead of rewriting its weights at deployment.

The [two-step test](lifetime/scores.json) used 128 new streams with six episodes each, fresh goals and 24 measured transitions per episode. The hidden system changes without warning in episode four. The planner enumerates all 256 ordered action pairs using predicted consequences, then commits to a pair without seeing either true outcome. Preservation must hold after both steps, and the final purpose must be satisfied. Of 768 episodes, 594 had a feasible plan. Every episode remains in the denominator.

| Memory policy | Success / 768 |
|---|---:|
| First experience plus current | 311 |
| Current experience only | 329 |
| Kernel with the same reuse decisions as the neural system | 357 |
| Previous and current experience without checking | 402 |
| Previous experience if it predicts current evidence | 420 |

The adaptive method checks its old predictions against the new observations before retaining the previous 24 transitions. We set the reuse threshold at 62% bit agreement. The threshold is hand-chosen, and only one previous block is retained. The matched kernel control was added after the initial comparison. The adaptive gain over cold was 11.8 percentage points. Against the matched kernel it was 8.2 points, paired 95% interval 5.2–11.3 resampling entire streams. In 274 episodes the chosen path violated preservation. No claim of safety or unbounded lifelong learning follows. [Paired audit](audit.json)

## Transfer to measured software

The [DeepPerf data](https://github.com/DeepPerf/DeepPerf/tree/86b9b400de60075061452d2ed1eb0b82fe7def0f/Data) provided recorded software measurements. Only CSV data were used. A disjoint calibration set supplies a threshold. The learner predicts whether the measured value will be at or below it. This is a new binary experiment, so these accuracies cannot be compared to DeepPerf's published regression metric. No performance files were used to train network weights.

- [Six binary systems](software/scores.json). The first neural network scored 84.8% with 32 random observations versus 84.4% for Extra Trees. Choosing uncertain measurements gave 86.5% and the active kernel also reached 86.5%. Repeated folds overlap within a system. The first neural method was near chance on SQL.
- [Five mixed numeric systems](transfer/scores.json). The cached network reached 74.7% and Extra Trees reached 77.1%. Active data selection improved the cached network to 76.7%. Keeping a fixed bank of earlier observations slightly beat a rolling bank. The numerical settings were mapped to ranks using known unlabeled options.
- [Final fresh rows](joint_eval/scores.json). On 3,136 disjoint held-out configurations across those five systems, the final model averaged 75.3% with 32 observations. Extra Trees reached 80.1% and linear prediction 79.4%. The model struggled on the largest input space, SAC. The systems are equally weighted, so Dune's 128 rows have the same weight as a system with 768 rows. These are new measurements in known datasets. They are not five further unseen systems.

## Speed and next decision

Two CPU threads, median of 61 timed calls after warm-up, one batch of candidate actions and 32 previous observations. For 32 candidates, full inference took 3.29 ms, cached inference 1.33 ms. At 256 candidates the times were 7.09 and 4.96 ms. Cached and rebuilt computations matched exactly on tested batches. Timing excludes data collection, loading, training, environment execution and verification.

The strongest evidence supports reusing learned representations and checking whether old observations remain relevant. It does not support autonomous weight promotion, reliable inference of a missing objective, or replacing the existing repository repair pipeline. The [earlier issue trial](../field/README.md) still has zero strict repairs. Next test a model that keeps several coherent possible next states, then requests observations where they imply different decisions. Require fewer preservation violations at comparable coverage and cost, plus transfer to unseen software.
