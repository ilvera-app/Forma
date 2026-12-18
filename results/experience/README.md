# Learning across environments

Forma now saves a shared neural learner and a separate memory per environment. It can reuse those memories across visits. Fixed V1 improved against the earlier neural model. The best hybrid score remains 79.61%. The fixed-input plateau is still open.

## Fixed V1

[Protocol](confirm/protocol.json) · [Predictions sealed before grading](confirm/lock.json) · [Scores](confirm/scores.json)

Each problem provides 32 observations and eight candidate actions. No simulator observations, hidden outcomes, domain names or seeds enter the predictor. Only one candidate meets both goals. These scores are action accuracy. The four tests below each contain 1,280 tasks.

| Panel | Earlier neural | New encoder | Combined |
|---|---:|---:|---:|
| Original | 313 | 398 | 415 |
| Fresh A | 327 | 410 | 418 |
| Fresh B | 364 | 428 | 446 |
| Alternate rules | 309 | 351 | 391 |

On the two predeclared fresh panels the combined model got 864/2,560 (33.75%), up from 691 (26.99%). There were 289 gains and 116 losses. The paired bootstrap interval for the improvement is +5.23 to +8.28 percentage points. The gains were concentrated in program transformations (142 to 206) and spatial tasks (103 to 225). Sequence changed from 79 to 80, arithmetic 127 to 126, and intervention 240 to 227. The no-decline gate failed. On 573 eligible tasks built from real NumPy unsigned integer operations, the combined model scored 262 against 268. Three draws lacked a valid task. These are isolated operations, not software repairs.

The [shared checkpoint](../../state/experience/partner.pt) contains 23,550 parameters including earlier neural components. [The associative encoder](../../discovery/associative.py) trained on 41,600 generated worlds. It uses covariance, a regularized matrix inverse and small neural networks to learn how inputs and outputs vary together. [The selector](../../discovery/reliability.py) learned to combine this network and the earlier neural predictor on 1,920 separate training contexts. It checks predictions against eight visible examples omitted from its calibration pass, then uses all 32 for the decision. Earlier [development results](general.json) were used to motivate calibration. The two fresh confirmation panels use new seeds.

## When measurement is possible

[Initial experiment](batch.json) · [Independent replication](external/scores.json) · [Timing](live/latency.json)

The optional sensor path schedules one fixed batch of neighboring inputs. It excludes all observations and candidate actions, receives only effects and reuses the 32 original goal judgments. The batch is determined before seeing any responses. A learned [local predictor](../../discovery/fast_experience.py) trained on 48,000 synthetic neighborhoods estimates missing effects. It does not search for solutions. This path requires a reliable resettable measurement source. Simulated readings from a faulty system cannot define intent.

| New panel | Original 32 only | Mean of nearby effects | Learned with 512 extra | Earlier interpolation with 512 extra |
|---|---:|---:|---:|---:|
| Fresh rules | 430/1,280 | 922 | **1,158** | 1,171 |
| Alternate rules | 390/1,280 | 842 | **1,077** | 1,099 |
| NumPy operations | 279/574 | 407 | **430** | 437 |

Two NumPy draws were ineligible. On the first panel of the earlier experiment, 512 uniform measurements scored 437/1,280, compared with 711 using the same baseline on targeted measurements and 1,138 with the learned predictor. In the first acquisition run a guard rejected adjacent candidate inputs. Their readings now stay missing. The [original seed list](initial-batch.json) and budgets were preserved. Extra measurement scores cannot count toward V1.

Single-request medians on CPU over 80 cases were 31.58 ms for the full fixed-input model, 7.91 ms with 96 observations and 9.04 ms with 512. The 512-reading 90th percentile was 16.22 ms. Those assisted timings include selecting the measurements, executing the small in-memory simulator and choosing the answer. They omit model loading and simulator setup. The assisted path runs a smaller network. All 80 decisions at each extra budget matched the original batched evaluation. This is inference with new measurements, not training 512 examples in 9 ms.

## Persistent experience from final consequences

[Learned update](../../discovery/experience.py) · [Checkpoint history](train.json) · [First trial](scores.json) · [Consolidation](consolidation/scores.json)

One learned optimizer trained across 28,800 randomly generated environments. The recurrent episodes include only starting conditions, ordered actions and final outcomes. The global optimizer learns to initialize local state from endpoint gradients. It does not receive intermediate answers. Generic flat practice was mixed into that training. The actual simulated evaluation families were excluded from practice. The shared optimizer and the V1 encoder are different components of the saved model. The optimizer alone scored 314/1,280 against 351 for the previous network on the first fresh V1 panel.

The eight-update learner improved 32-episode accuracy but failed to use larger contexts well. The revised system averages initial weights from balanced groups of 32 episodes and refines them on the verified history. On a new 48-context comparison with 320 local updates, the following percentages require every final state bit to match after 12 steps. The warm arm also pays for eight learned initialization updates.

| Episodes | Scratch | Shared initialization |
|---|---:|---:|
| 32 | 17.55% | 29.73% |
| 128 | 58.11% | 67.84% |
| 512 | 82.85% | 85.69% |

[Six additional families](unseen/scores.json) with 32 episodes and 128 refinements gave 23.95% from scratch, 28.47% from the initial untrained optimizer and 29.97% from the trained optimizer. The specific benefit from pretraining was only 1.50 points here. The requirement of five points over both controls failed. The trained arm predicted both outcomes correctly on only 3.16% of intervention pairs where the outcome actually changed. This is an important failure even when overall accuracy improves.

[Thirty-six continuing systems](live/scores.json) were updated four times and reloaded after every visit. Exact forecasts rose from 29.97% to 57.47%, 72.44% and 83.44%. Restarts preserved predictions exactly. New updates still lost some earlier successes. The local memory retains the observation history and parameters. Shared weights remain frozen during visits. No autonomous global self-improvement is claimed.

[Sixty additional streams](stream/scores.json) across six less familiar families used [batched updates](../../discovery/parallel_worlds.py). Exact forecasts reached 32.68%, 55.27%, 65.28% and 66.91%. At 2,048 episodes the greenhouse, scheduler and workflow were perfect on this finite test, but the counter and mixer remained near chance. Adding experience alone did not remove the plateau.

[Timing measurements](live/latency.json) cover 512 completed episodes per system and 128 refinements. Collection took 2.78 ms median, while a single system took 1.05 s median to adapt. A batch of 12 systems took 2.19 s total on one CPU thread. The four larger [60-system updates](stream/time.json) took 3.5–6.7 seconds each on two threads. The original timing writer failed on mixed key types after predictions were saved. The [format fix](live/timing-format.json) preserved scores, and timing was run separately.

## Working interface

Use [ParallelWorlds](../../discovery/parallel_worlds.py) from Forma with the saved shared models. Each episode batch consists of signed binary start states, action sequences and final outcomes. Reuse a key only when the sensor and action schema is stable.

~~~python
from discovery.parallel_worlds import ParallelWorlds
from pathlib import Path

path = Path("my-processes.pt")
brain = ParallelWorlds.load(path) if path.exists() else ParallelWorlds()
brain.update("project-a", [(starts, events, final_states)])
prediction = brain.forecast("project-a", new_starts, new_events)
brain.save(path)
~~~

The optional V1 interface is brain.choose(x, z, r, q). It never calls a simulator by default. Supply observe and budget=512 only for the separate measurement mode. The [60-system example archive](../../state/experience/stream/current.pt) includes synthetic observations. Keep new work in a separate session file. Stored data grows with visits.

To replay the sealed evaluations locally, run the following from Forma.

~~~powershell
python -B -m evaluation.experience_confirm grade
python -B -m evaluation.experience_external grade
python -B -m evaluation.experience_transfer grade
python -B -m evaluation.experience_replay grade
python -B -m evaluation.experience_unseen grade
python -B -m evaluation.experience_live grade
python -B -m evaluation.experience_stream grade
python -B -m unittest discovery.test_experience_store
~~~
