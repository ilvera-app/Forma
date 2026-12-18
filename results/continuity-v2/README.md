# Learning hidden dynamics and retaining experience

Forma learned two small deterministic processes that had stayed near chance after 2,048 observations. General V1 is still on its plateau. The temporal learner is available in [Continuing](../../discovery/continuing.py). The previous neural decision policy remains the default.

## What changed

The earlier recurrent model learned from random sequences. Several hidden transitions were compatible with its observations. Repeating more of the same observations did little to distinguish them.

* For reversible processes, Forma observes runs with a common tail. A neural inverse learns how to undo that tail from the endpoints. It generates its own targets for the first action of longer runs. [Model](../../discovery/tensor_process.py)
* For additive processes, a neural layer learns rotations whose accumulated phase agrees with the observed final state. A rank check detects missing directions. The decoder uses moments of the learned phases. [Encoder](../../discovery/spectral_encoding.py)
* A [controller](../../discovery/active_continuity.py) checks predictions on eight reserved local observations. It can stop after 64 or 128 episodes, or extend practice to 2,048. Uncertain systems can still use the recurrent learner or the larger ensemble.

These are deliberately designed mathematical biases and measurement protocols. The learner receives starts, action sequences and final states only. It receives no family names, simulator code, intermediate labels or test feedback. It uses gradient training, tensor operations, fixed routing checks and a mathematical decoder. It does no program search. The change includes better experiments and extra computation. A [fixed attention control](tensor/scores.json) also solved mixer at 32 episodes, so that gain cannot be attributed solely to neural training.

## Independent tests

Each system has six binary state channels, four binary action channels, and reset access. Practice uses sequences of length 3 through 6. A prediction counts only when the entire final state matches. Queries include pairs that differ by one action bit. Seeds and model versions were recorded before scoring. The development runs informed the design.

| Fresh systems | 1 step | 12 steps | 256 steps |
|---|---:|---:|---:|
| [Nine families, 108 contexts](active/scores.json) | 13,449 / 13,824 | 13,782 / 13,824 | 13,801 / 13,824 |
| [Four families with changing rules, 48 contexts](novel/scores.json) | 6,144 / 6,144 | 6,144 / 6,144 | 6,144 / 6,144 |
| [Previous learner on the same 48, retrospective control](novel/control/scores.json) | 254 / 6,144 | 116 / 6,144 | 107 / 6,144 |

Across 24 new counter and mixer contexts, 23 used 64 episodes and one used 128. All predictions matched at all three horizons. In the nine-family run, tally missed 369 one-step predictions and greenhouse missed six. All 42 errors at 12 steps were in tally. The average budget across these 108 contexts was 1,388.

The [new rules](../../evaluation/novel_continuity.py) vary increments, offsets, parallel counters, binary mixing and conditional permutations. Of 48 systems, 28 used 64 episodes, two used 128 and 18 used 2,048. Mean cost was 811 episodes. Fitting took about 48 seconds across four batches on this CPU. The earlier learner used 2,048 random episodes for each. These families are related to the designed mathematical biases. The tests do not establish generalization to arbitrary programs, noisy observations or irreversible environments.

## What the exhaustive check establishes

[First audit](active/audit/scores.json) · [Changed-rule audit](novel/audit/scores.json) · [Reload comparison](restart.json)

After locking predictions, a separate verifier checked all 64 states times 16 actions for each covered system. The check passed for 60 of 108 original-family contexts and all 48 changed-rule contexts. The other 48 contexts use continuous hidden states outside this check. They remain unverified.

For a discrete recurrent model, an identical one-step map gives identical trajectories by induction. For [integer phases](../../discovery/exact_phase.py), the verifier checks that decoding recovers every state and that updating an encoded state gives exactly the code of the true next state. For a weighted ensemble it checks a sign-rounded branch only when its weight exceeds all other votes combined. The result assumes deterministic computation and the tested transition law. This is a finite audit of the compiled predictors, not a proof about arbitrary floating-point implementations. Replaying all 59,904 sampled forecasts with the integer decoder changed zero predictions. Audit tables are never read by the learner.

## Shared learning and forgetting

[Original 2,048-episode comparison](pooled/scores.json) · [Initial failure at long horizons](fast/scores.json) · [First shared stream](foundation/general/scores.json) · [Rehearsal](plastic/general/scores.json) · [Projection](projected/log.json) · [Student versus teacher](steady/scores.json)

Shared training saves optimizer state, replay, protected examples and the network. The projected learner accepted 4 of 12 updates over 14,400 synthetic environments. It protected exact retained effect vectors, which are training constraints. Late gains were tiny. The independently tested slow teacher failed to beat its first checkpoint. Local process memories are saved separately. New studies can add observed episodes to shared replay without rewriting old process predictors. The runtime updates only when supplied observations. It runs no background service.

The [final blind V1 trial](transport/general/scores.json) used a [network trained on 26,400 random circuit environments](transport/protocol.json) and the projected shared weights. Each task gives 32 demonstrations and eight choices. There is one correct action and no extra measurement. The fixed panel is reused for comparison. The fresh panels use new seeds from the same benchmark generator.

| Decision panel | Frozen neural | Candidate |
|---|---:|---:|
| Fixed V1 | 415 / 1,280 | 427 / 1,280 |
| Two fresh V1 panels | 857 / 2,560 | 873 / 2,560 |
| Alternate rules | 396 / 1,280 | 407 / 1,280 |
| NumPy operations | 553 / 1,145 | 552 / 1,145 |

The fresh difference is +0.625 percentage points. The paired 95% bootstrap interval runs from −0.16 to +1.45 points. There were 61 gains and 45 losses. The candidate failed the five-point improvement and zero-loss requirements. Seven NumPy draws were ineligible. No real repository repair gain was established.

## Running and reviewing

The runtime is single-writer. Use a new directory for each independent stream. The [integration test](../../discovery/test_continuing.py) shows the observation callbacks, two studies, restart, reuse and corruption rejection. Calling `study` with multiple suitable contexts also proposes a shared update. Calling `observe` accepts a stream of externally verified contexts plus a guard batch. The caller supplies real observations. The shared policy candidate is opt-in. The temporal and general decision paths retain distinct neural components.

Run the commands below from the Forma directory to verify saved results without retraining. The two proof commands read frozen forecasts and recompute the transition checks. Keep the saved locks and use a separate results directory for any new experiment.

```powershell
python -B -m unittest discovery.test_continuing discovery.test_continuity_v2
python -B -m evaluation.active_continuity_trial grade
python -B -m evaluation.novel_continuity grade
python -B -m evaluation.continuity_proof grade
python -B -m evaluation.novel_proof grade
python -B -m evaluation.novel_baseline grade
python -B -m evaluation.transport_general grade
```
