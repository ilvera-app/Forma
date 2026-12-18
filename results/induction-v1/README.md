# Forma · Broader training and longer decisions

16 December 2026 · [Offline comparison](scorecard.html) · [CPU inference package](forma-induction.zip) · [Previous candidate](../recurrent-v1/README.md)

**Research decision** — The revised candidate exceeded 75% on the original synthetic benchmark and on new cases from the same mechanisms. Retain it for research. The broader transfer and training-objective checks remain open. No editor or default solver was upgraded. There is no new repository repair result.

## Revised candidate

| Cases | Previous conservative | First model on these cases | Revised | Choice and exact effect | Constraint failures |
|---|---:|---:|---:|---:|---:|
| [Original 1,280](revision/v1.json) | 738 | 950 | **1,019 (79.61%)** | 935 | 163 |
| [Fresh 1,280](revision/fresh.json) | 745 | 931 | **1,007 (78.67%)** | 926 | 171 |
| [Alternate 1,280](revision/alternate.json) | 610 | 788 | **788 (61.56%)** | 632 | 205 |
| [NumPy 574](revision/software.json) | 335 | 324 | **324 (56.45%)** | 244 | 162 |

The first result on the original test was 950/1,280. After reviewing it we added [partial alignment](../../discovery/partial_order.py), retaining the same weights and decision rule. It contributed 69 additional successes on the original cases and 76 on a new set of 1,280. Its entire gain was on Python list transformations. It never activated on the new alternate or software cases. The new holdouts were drawn after that change and [locked before grading](revision/design.json).

| Domain, 256 cases each | Previous original | Revised original | Revised fresh | Revised alternate |
|---|---:|---:|---:|---:|
| Python list transformations | 152 | 243 | 245 | 149 |
| Arithmetic | 157 | 256 | 255 | 250 |
| Spatial | 256 | 256 | 253 | 252 |
| Sequences | 53 | 52 | 52 | 44 |
| Interventions | 120 | 212 | 202 | 93 |

The revised model gained 20.47 percentage points over the previous candidate on fresh cases (paired 95% case bootstrap interval +18.12 to +22.89). It gained 13.91 points on alternate mechanisms (+11.56 to +16.25). Spatial dropped by one case on the fresh draw, and the alternate list tasks dropped from 160 to 149. Both fail the preset no-decline requirement. The alternate arithmetic gain alone was 179, against an overall gain of 178. The result outside arithmetic there was essentially flat.

For NumPy, two right-shift cases lacked enough variation for the owner to generate a valid question. This suite tests numerical behavior, with no supplied source code. It does not show improvement on programming projects. The previous [historical study](../field/README.md) still has zero independently verified repairs across 181 reports.

## What moved the score?

| Revised architecture | Original | Fresh | Alternate | NumPy |
|---|---:|---:|---:|---:|
| Before new training, existing backbone | 807 | 778 | 663 | 340 |
| First training checkpoint | 940 | 945 | 783 | 338 |
| Narrow practice | 940 | 942 | 783 | 340 |
| Diverse practice, predict effects | 1,025 | 1,024 | 780 | 330 |
| Diverse practice, decision objective | 1,019 | 1,007 | 788 | 324 |

Training added 212 correct original choices relative to the initialized revision. Diverse decision practice beat narrow practice by 65 on new draws (+5.08 points, interval +3.67 to +6.64), but only five on alternate mechanisms (+0.39 points, interval −0.70 to +1.56). The effects-only control beat decision training on the fresh sample by 17 (+1.33 points for effects only). We retained the preselected decision objective for reporting. We did not switch to the highest-scoring control.

Removing the numerical term from the revised model cost 98 original successes. Removing dependency energies cost 95. Removing the transformation term cost 272. These are separate interventions on the same weights and cannot be added up. The original cases and mechanism designs have been inspected before, so this is evidence of specialization as well as learning.

## What the learner was given

The same model and decision procedure are used for every family. The data owner supplies 32 anonymous examples and eight new inputs. Each example has twelve input bits, eight effects and two judgments. One candidate satisfies both requirements. No task name, hidden mechanism, target effects, or answer key is supplied at inference. The solver ranks actions by estimated joint success. The original cases were already known to the research team. Fresh cases test new draws and alternate mechanisms change the generator and preferences. None of these evaluations is an externally administered intelligence test.

The [new model](../../discovery/inductive_model.py) scores complete effects. It integrates frozen neural forecasts, linear identities and the following engineered hypothesis families.

* [Latent numerical coordinates](../../discovery/latent_factors.py) search for three disjoint, sparse integer fields and their offsets, a product plus a residual, modular truncation and an unknown output bit order. The search lifts matches from low to high significance. It replays every observation before returning a proposal. This prior strongly suits the arithmetic generator. It is not unrestricted mathematical discovery.
* [Conditional dependencies](../../discovery/conditional_laws.py) estimate compact local Boolean relationships among input and effect channels and a shared context in which the rules may change. The method scores possible states using their agreement with those relationships. It can admit cycles and false dependencies.
* [Transformation search](../../discovery/recode.py) tries to explain irreversible outcomes by finding a region in which the output is a compressed code for a conserved quantity. The [revision](../../discovery/partial_order.py) allows unobserved values in that region, infers consistent assignments from the visible channels and verifies the recovered code against the original observations.

These are human-provided mathematical search methods. The network learns to weight evidence, calibrate joint utility and rank decisions. The new algorithms do not contain domain-name switches or stored answers. The overlap between the operators we designed and the structures in this benchmark makes transfer tests essential. The solver still enumerates 256 outcomes and uses a bounded search. It does not scale directly to repository-sized state spaces.

## Broader learning and decision training

[Practice design](protocol.json) · [Training record](training.json) · [Training implementation](../../discovery/diverse_training.py)

Four rounds added 800 training worlds and 160 new validation worlds each. Every practice world supplied 32 visible examples and 16 candidate actions with executed outcomes for training. Multiple actions could work, or none. The ten practice families covered earlier procedural experience, sparse truth tables, switching networks, numerical equations, random circuits, coupled effects, recurrent streams, lossy projections, noisy mappings and polynomials. The narrow control received the same number of worlds from the earlier generator alone. It includes a mix of mechanisms itself. The control was not restricted to one question.

The new decision model optimized full effect likelihood, success probability and relative action ranking. The state-only control optimized effect likelihood. Both controls and the decision model used the same starting parameters and optimizer step counts. The decision policy retained a checkpoint only if validation decision loss decreased without a loss in successful choices. All four passed. Controls always took their scheduled updates. The narrow control failed the practice criterion in round three. Only one training seed was run. Comparisons are evidence about these runs, not guarantees about all training runs.

The last gate gained only one decision out of 160 over its incumbent. Its effect loss got slightly worse. The gates measure different practice samples at each round, so success counts should be compared inside each round. The practice gate does not guarantee improvement in downstream decisions.

## First trial, kept on record

[First protocol](trial/design.json) · [Original](trial/v1.json) · [Fresh](trial/fresh.json) · [Alternate](trial/alternate.json) · [Software](trial/software.json) · [Full data audit](full-audit.json)

| Checkpoint or control | Original /1,280 | Fresh /1,280 | Alternate /1,280 | NumPy /573 |
|---|---:|---:|---:|---:|
| Previous conservative candidate | 738 | 735 | 612 | 340 |
| New architecture before training | 758 | 740 | 673 | 340 |
| First training checkpoint | 870 | 865 | 792 | 333 |
| Narrow practice | 869 | 859 | 775 | 348 |
| Diverse practice, effects only | 958 | 920 | 791 | 338 |
| Diverse practice, decision objective | 950 | 921 | 795 | 317 |

The decision model gained 62 choices over narrow training on fresh cases and 20 on alternate mechanisms. The paired 95% case bootstrap intervals were +3.44 to +6.33 and +0.39 to +2.81 percentage points. The objective itself did not reliably beat effects-only training. The first model achieved 74.22% on the original test, 11 decisions short of exceeding 75%. It underperformed the previous model on NumPy by 23 choices and regressed in a subset of alternate domains. Three of 576 software trials lacked enough variation for the owner to construct a valid question.

## Long tasks: what failed?

[Prediction protocol](horizon/design.json) · [Rollout scores](horizon/scores.json) · [Goal choices](horizon/choices/scores.json) · [Off-policy feedback](horizon/feedback/scores.json)

We compiled and locked transition forecasts before scoring 48 new environments. Each supplied 32 state changes. They use deques, byte arrays, sets, registers, a propagation process or a pipeline with randomized wiring. Each trial starts from a state-action input absent from the examples. Later inputs may revisit observations. Every world has eight available control words. At each step the system feeds back its most likely state. The independent targets are computed by the owner after locking. The long trial used the first model. A [follow-up applicability check](horizon/applicability.json) found that the extra partial-order mechanism produced no proposal on any of these 48 grids.

| Actions | Correct endpoint | Entire path correct | True state every 4 steps | True state before every step | Plan choice |
|---|---:|---:|---:|---:|---:|
| 1 | 39.06% | 39.06% | 39.06% | 39.06% | 42.62% |
| 4 | 23.34% | 16.70% | 23.34% | 43.23% | 41.38% |
| 8 | 21.84% | 11.91% | 25.33% | 46.29% | 38.85% |
| 16 | 23.54% | 10.35% | 27.60% | 46.97% | 39.08% |
| 64 | 22.88% | 9.60% | 28.19% | 47.88% | 39.54% |
| 128 | 22.27% | 9.54% | 27.54% | 48.08% | 40.34% |

The first four metrics share 3,072 trajectories per horizon. Refreshing state is privileged and never enters the main score. Only 293 trajectories remained exact through all 128 actions. Of those, 256 came from the pipeline family and 36 from propagation. The other four families together contributed one. At 128 actions the untrained architecture reached 791 correct endpoints versus 684 for decision training. The prior transition-memory model reached 711. This exposes a major limitation of one-step training.

In the separate planning test, eight possible action sequences share one start. Each uniquely reachable endpoint is tested as an explicit target. The solver selects the predicted endpoint closest to the target by Hamming distance. At 128 steps it chose correctly on 6,257 of 15,509 eligible targets out of 24,576 possible targets. The earlier transition-memory method reached 6,826. The eligible set changes with horizon. This tests selection among supplied options, not generating a plan from scratch.

### Does extra practice repair the long-horizon failure?

In a separate experiment the earlier transition-memory learner acquired 96 additional verified observations, using controls disjoint from the evaluation controls. At 128 actions, active practice reached 400 correct endpoints out of 3,072, random practice 415, and no extra practice 290. The world-level paired intervals include zero for active versus each comparator. Active selection did not earn a promotion. This experiment updated local memory only and never supplied extra evidence to the primary benchmark.

## Verification, speed and use

[Revised evaluation code](../../evaluation/revision_trial.py) · [Revision audit](revision/audit.json) · [Long-task code](../../evaluation/long_induction.py) · [Latency](revision/latency.json)

The audit rebuilt 7,040 unique demonstration input sets from training, validation and the narrow control. It found no repeated set among the 4,414 eligible revised evaluation cases and no overlap between demonstration inputs and candidate inputs within a case. It reconstructed all scores from the hidden effects and judgments. An early audit checked only the first member of each eight-world practice packet. The linked full audits include all eight. This check covers the new practice runs. It cannot certify every historical pretraining artifact, unknown algorithmic similarity or complete independence from the benchmark design. The confidence intervals resample cases within the tested mix. They do not model variation between future domains.

Median single-case CPU time across 50 paired runs was 52.23 ms for the revision and 14.62 ms for the previous conservative model. The revised 90th percentile was 122.16 ms. Timings include observation processing and exclude model loading and external execution.

Extract the [portable package](forma-induction.zip) into an empty folder. Tested with Python 3.12, NumPy 2.5.5, SciPy 1.18.1 and CPU PyTorch 2.15.0. The archive has both inference variants and eleven tests. The example is synthetic and separate from the evaluation.

~~~text
python -B -m discovery.inductive_revision example.json
python -B -m discovery.inductive_demo example.json
python -B -m unittest discovery.test_inductive discovery.test_partial_order
~~~

From the full checkout the following commands regrade stored forecasts, check the episode split and rebuild the offline scorecard without training.

~~~text
python -B -m evaluation.induction_trial grade
python -B -m evaluation.revision_trial grade
python -B -m evaluation.induction_audit
python -B -m evaluation.revision_audit
python -B -m evaluation.long_induction grade
python -B -m evaluation.long_choice grade
python -B -m evaluation.long_practice grade
python -B -m evaluation.induction_card
~~~

**Next decision** — Freeze this candidate as a comparator. Focus on temporal ambiguity and failure recovery. A stronger objective should have to beat the effects-only and earlier memory controls on fresh long sequences, including sequences where the correct state cannot be recovered after an error. Re-test NumPy behavior and repository tasks separately before drawing conclusions about software engineering.
