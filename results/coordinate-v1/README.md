# Shared neural coordinates and continual decisions

[Runtime](../../discovery/continual_policy.py) · [Final protocol](release/protocol.json) · [Prediction lock](release/lock.json) · [Scores](release/scores.json) · [Earlier checkpoint audit](audit.json)

## Decision

The final neural policy passed its stated V1 gate. On eight fresh panels containing 10,240 tasks, it gained **1,488 correct actions and lost zero prior successes** against the frozen neural default. The paired improvement was 14.53 percentage points with a 95% case bootstrap interval of 13.88 to 15.20 points. This is a result on V1. It is concentrated entirely in two families.

| Test | Previous | Final |
|---|---:|---:|
| Eight fresh panels | 3,387 / 10,240 (33.08%) | 4,875 / 10,240 (47.61%) |
| Reused original V1 | 415 / 1,280 | 614 / 1,280 |
| Alternate rules and goals | 376 / 1,280 | 376 / 1,280 |
| NumPy operations | 528 / 1,148 | 568 / 1,148 |

Four NumPy draws were ineligible. The earlier 79.61% hybrid result used explicit structural inference, including search. It is outside this neural-only comparison.

| Fresh V1 family | Previous | Final | Net gain |
|---|---:|---:|---:|
| Arithmetic | 471 | 1,042 | +571 |
| Spatial | 830 | 1,747 | +917 |
| Intervention | 899 | 899 | 0 |
| Program transformations | 826 | 826 | 0 |
| Sequences | 361 | 361 | 0 |

Each family has 2,048 tasks. On the same fresh cases, the network predicted 33,513 of 81,920 complete effect vectors correctly. Among 24,510 rated at least 95% likely to be correct, 175 were wrong. Protected action outcomes do not imply perfect predictions.

## How much did continuing to learn contribute?

| Shared experience | Correct actions on the final 10,240 |
|---|---:|
| Cautious neural proposal before accumulated support | 4,411 |
| First 1,056 environments | 4,478 |
| 8,448 environments | 4,840 |
| Final revised policy after 16,896 environments | 4,875 |

The last block gained 36 and lost one compared with stage eight. Its 0.34 point net improvement is negligible. The final policy outperformed the original neural default without losing an original win on these panels. It **did not** preserve every intermediate checkpoint win. A static alternative using the less restrictive acceptance rule got 4,996, which limits what can be credited to online learning. The most permissive diagnostic got 5,053 but lost 992 prior wins.

[Live runtime check](release/runtime.json) measured a 43.4 ms median and 51.3 ms 90th percentile for one CPU thread after loading. All 100 single-context results matched their batched predictions. The 88 automated tests included replay rejection, persistence, failed writes, disjoint panels, projection correctness and removal of the analytical decoding path.

## How the representation is learned

A task supplies 32 examples of 12 signed input channels, eight observed effects and two judgments. The model receives eight unfamiliar inputs and chooses one. Each task has one acceptable choice. Random selection gives 12.5%. V1 measures action accuracy under this particular distribution. It does not measure a percentage of human intelligence.

1. [Fit a coordinate system](../../discovery/latent_coordinates.py). Given demonstrated inputs X and effects Y, compute the residual after projecting Y into the span of X and a constant. The null space of that residual gives combinations of effects whose values can be predicted directly. This produces a task-specific projection matrix. Unallocated input channels can modulate the remaining subspaces in a second pass.
2. [Decode the quantities](../../discovery/coordinate_network.py). A recurrent neural reader recovers effect channels in order of measurement strength. A separate [conditional neural map](../../discovery/emergent_field.py) generates coefficients for interactions between channels. A [reliability network](../../discovery/implicit_coordinates.py) estimates which forecast is trustworthy from demonstrations and learned signals.
3. [Judge the proposed change](../../discovery/latent_judge.py). A new judgment network and the earlier neural reader evaluate the effects. If forecasts disagree or the evidence is weak, the earlier policy retains its action. The final rule requires agreement with a second confidence check.
4. [Learn from consequences](../../discovery/orthogonal_evidence.py). Verified gains add positive evidence in directions orthogonal to previously observed conflicts. A [one-sided correction](../../discovery/coordinate_revision.py) can revise mistaken promotions. It is trained on measured outcomes and checked against previous correct decisions before adoption.

The system infers new coordinates and interaction weights inside a human-designed mathematical family. It cannot invent an unrestricted new mathematical language. The tensor product over unused input channels is capped at five channels because its width grows exponentially. All feature blocks are computed together. There is no search through programs, answer lists beyond the eight supplied choices, permutations, or rule candidates. The final decoder receives no interval-based output reconstruction. Prediction never calls the benchmark simulator or gets extra observations.

The reader and nonlinear field each trained on 28,800 generated contexts. The judgment head trained on 204,800 generated functions. Reliability used 8,448 additional practice contexts. The online experiment then processed 16,896 completed contexts. Training uses random measurements, routing circuits, threshold logic, registers, aggregates, sparse networks and randomly generated preferences. Training generators are separate from the benchmark. We knew the benchmark families during development. Fresh seeds test new instances, while alternate mechanisms test a harder form of transfer.

## Tests of the learning claim

* The [first independent result](general/scores.json) improved decisions from 852 to 1,121 out of 2,560. The mathematical control with the earlier goal network scored 1,149 and lost one prior success.
* On a [separate attribution panel](controls/scores.json), the learned reader predicted 3,915 of 10,240 complete effect vectors correctly. The previous encoder got 1,120. An untrained reader got 96. A strong mathematical decoder with the earlier goal network achieved 633 correct actions versus 625 for the then-current learned policy. There is no evidence the learned system beats that mathematical control overall.
* The [initial stream](confirmation/scores.json) admitted one of eight updates. [Protecting measured decisions](protected/log.json) admitted six. [Independent tests](progression/scores.json) found two reversals between intermediate checkpoints. A [monotone update](orthogonal-trial/scores.json) removed those reversals on a separate panel, but could retain mistakes.
* Removing the hand-coded interval decoder preserved the gain. In the [neural decoder test](implicit/general/scores.json) the eight checkpoints scored 2,237, 2,259, 2,392, 2,403, 2,419, 2,428, 2,437 and 2,456 out of 5,120. The frozen policy got 1,693. A fixed, less conservative acceptance rule got 2,485. This places a ceiling on improvement through trust calibration alone.
* The [pooled audit](audit.json) covers the same pre-correction checkpoint in four disjoint trials. Stage eight scored 9,816/20,480 versus 6,759 for the previous network. It gained 3,060 wins and lost three. On the 15,360 cases common to stages eight and sixteen, the second block of training added only 55 net wins, or 0.36 percentage points. The improvement had flattened.
* The [first correction](correction/general/scores.json) erased 190 independent V1 wins and gained one. It was rejected. The revised correction fixed both [observed harmful promotions](revision/scores.json), retained all previous measured wins and caused [zero net change and zero lost wins](revision/general/scores.json) relative to the unrevised sixteen-stage checkpoint on 5,120 fresh cases. This does not guarantee future retention.

The online update learns when to act on the inferred representations. The underlying effect networks remain fixed during that phase. No evidence supports continuous, unbounded improvement or broad transfer to repository repair.

## Reproduction and use

Run from the Forma directory. The grader reuses locked predictions. The audit checks source hashes, prediction locks, disjoint seeds and identical fixed-panel actions across checkpoints.

```powershell
python -B -m unittest discovery.test_coordinate_runtime
python -B -m evaluation.coordinate_release grade
python -B -m evaluation.coordinate_audit
```

[Independent trial code](../../evaluation/coordinate_release.py) · [Decoder training](../../evaluation/coordinate_fit.py) · [Reliability training](../../evaluation/implicit_fit.py) · [Continued training](../../evaluation/coordinate_continuation.py) · [Repair and verification](../../evaluation/coordinate_revision_fit.py)

```python
from discovery.continual_policy import ContinualPolicy

policy = ContinualPolicy("state/local-experience.pt")
action = policy.choose(x, z, r, q).item()
# Only after all eight judgments have actually been observed
report = policy.observe(x, z, r, q, actual)
```

Use signed values −1 or +1. One packet has shapes X (32, 12), Z (32, 8), R (32, 2), Q (8, 12) and actual (8, 2). The response is a zero-based index. Batches add a leading dimension. Keep evaluation outcomes out of the learning stream. The single-writer runtime loads its checkpoint on restart. It needs a trusted source of completed episodes and does not run in the background. Deduplication and retained conflict checks use growing storage. The new interface leaves the historical models and temporal memories intact.
