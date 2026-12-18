# Learning what should happen when the observed system is wrong

**Decision.** Preserve the fixed V1 incumbent. There is a repeatable gain on simulated multistep consequences with explicit evidence of user preferences. The fixed-input general reasoning plateau remains. No repository solver, language decoder or general-purpose intelligence claim follows from these trials.

## Why the scores differed

The [archived V1 study](../contrast-v1/README.md) reports 1,019/1,280 (79.61%) on the fixed interface. On those same problems it reached 1,190 (92.97%) and 1,207 (94.30%) when allowed up to 192 and 384 extra simulator observations. I could not verify an exact 91% fixed score. The later 1,006 result was a rejected candidate. The fixed incumbent uses hybrid reasoning, including explicit structural inference.

The [new neural-only V1 test](coupled-trial/general.json) uses the original 32 demonstrations and eight choices. It performs tensor operations and neural inference with no enumeration of potential solutions, code execution or access to the simulator at inference. The new adaptive predictor got 298/1,280 (23.28%) on the original and 337 (26.33%) on a new draw. The [former neural network](general.json) scored 313 and 359. Intermediate [higher-order models](moments/general.json) also failed to establish a gain on both panels.

A [grader-only diagnostic](bottleneck.json) isolates two stages. The metric network correctly predicted every effect bit on just 6.84% of fresh candidate actions. Given those predictions, it chose 322 correct actions. Replacing its predicted effects with the true hidden effects after sealing predictions raised this to 1,229/1,280 (96.02%). This intervention changes the information available. It measures the ability to apply learned judgments to given outcomes. It does not show general understanding of user intent.

## What changed in the model

The [first network](../../discovery/intent_field.py) exchanged messages between observations and anonymous input coordinates. The [second](../../discovery/intent_metric.py) learned how to weight evidence based on interactions between pairs of variables. The [third](../../discovery/moment_mind.py) also used dense third-order products. The [first test](scores.json) and [second test](moments/scores.json) used synthetic everyday policy decisions with partially reviewed examples, plus a separate test on real handwritten digits from the bundled scikit-learn dataset. The 4×4 grid was flattened before duplicate checks following a shape error. The original seed lists were retained.

With 16 reviews, adding higher-order terms and varied training raised balanced accuracy across seven synthetic policies from 71.0% to 76.0%. Removing the three-switch task reversed the comparison, 74.2% to 72.1%. Handwriting was 80.3% versus 77.4%. This failed the generalization criterion. The task assigned binary user preferences over pairs of digits. The model did not learn digit names or see raw video.

[Early rollouts](rollout/scores.json) were strong except on a buffer with coupled updates. The [new network](../../discovery/coupled_field.py) learns when a single change affects several outputs at once. A [neural gate](../../discovery/consequence_gate.py) estimates which predictor to trust by withholding the last quarter of past measurements, then blends predictions based on their performance and confidence. Its weights are frozen during evaluation. No test outcome is used. Training used generated conditional assignments, random circuits, sparse projections and nonlinear synthetic responses. The structure of the networks and the evidence interface are human-designed. The learned predictor receives no simulator name or rule table.

## Predicting consequences over time

[Locked nine-system trial](coupled-trial/scores.json) · [Paired uncertainty estimates](audit.json)

Each of 432 independently sampled contexts has 64 trusted state transitions, 32 judgments on states, and 16 pairs of future event sequences. Each pair differs in one event bit at the first step. State and event coordinates are anonymized. The model predicts six state bits after each of 12 events, feeding its own forecast into the next step. No intermediate answer is given. Short transitions may recur. The audit separately measures first steps absent from the support data.

| Measure | Prior neural | Adaptive |
|---|---:|---:|
| Exact state at step 1 | 89.75% | 92.30% |
| Exact state at step 12 | 68.02% | 73.08% |
| Exact at every step | 59.45% | 66.88% |
| Correct final judgment | 86.75% | 88.73% |
| Both states correct where intervention changed the state, across all steps | 66.67% | 71.92% |

The final-state improvement was 5.06 percentage points, with a paired 95% interval of +3.83 to +6.32. Seven systems improved, one tied and storage regressed by 1.82 points. The new dispatch, rotation and storage systems averaged 43.38% versus 33.59% previously. The coupled model alone reached 50.46% there. This misses the requirement to beat every control on those three systems. The adaptive model remained weak on storage (13.9%), buffer (27.9%) and rotation (40.4%).

## Same behavior, different intended consequences

[Paired preference test](twins/scores.json) · [Owner](../../evaluation/preference_twins.py)

Both simulated users observe the same mixed device history. One bit per demonstration indicates whether its generating process is approved. This is reliable supervision by construction, including where two processes happen to give the same output. There is no corrected output for rejected demonstrations. A fixed filter retains the 32 approved examples out of 64. Both competing neural models get the same filtered evidence. The model must infer how each approved process will behave on a new sequence. The first state and action are disjoint from support examples.

Over 288 contexts and 4,608 paired futures, exact final state for both users rose from 45.81% to 50.28%. The 95% paired interval for the gain was +2.65 to +6.32 points. Ignoring approval gave 5.73%. On the 4,115 queries where the users' correct final states diverged, the new model got both right 1,940 times versus 1,742 previously. Ignoring approval makes that impossible by construction. Both complete paths were correct only 32.90% of the time. This demonstrates dependence on approval history. It does not demonstrate recovering unexpressed preferences from behavior alone.

Intervals resample whole contexts within fixed simulation families, using 6,000 replicates. They describe variation within these tasks. The simulations and their procedural variants are not a representative sample of real human activity. This pass did not rerun V2. Simulated review labels are much stronger evidence than an ambiguous natural-language issue.

## Reuse and verification

[ReviewedProcess](../../discovery/reviewed_process.py) is opt-in. Inputs are signed binary states, actions, observed next states, binary review flags, starting states and future events. An optional set of reviewed state judgments produces separate approval logits. With no preference examples the model returns no judgment. It abstains on fewer than four reviewed transitions. This minimum is an engineering check, not a reliability guarantee. No persistent online weight changes or project edits occur.

From Forma, use the existing sealed predictions and checkpoints.

~~~powershell
python -B -m evaluation.intent_field_scoring grade
python -B -m evaluation.intent_field_general grade
python -B -m evaluation.intent_bottleneck
python -B -m evaluation.moment_trial grade
python -B -m evaluation.moment_general grade
python -B -m evaluation.rollout_trial grade
python -B -m evaluation.coupled_trial grade
python -B -m evaluation.coupled_general grade
python -B -m evaluation.preference_twins grade
python -B -m evaluation.paired_process_audit
python -B -m unittest discovery.test_reviewed_process
~~~

The next constraint to remove is the assumption that an entire transition is approved or rejected. A user may observe only the final consequence and leave the intermediate states unlabelled. The current model needs a way to infer those hidden steps and express uncertainty when different explanations fit the same observations.
