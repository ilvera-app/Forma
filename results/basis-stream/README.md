# Continual learning and learned representations

The automated training loop works on signed observations. It learned to predict more outcomes in the practice distribution. It made **zero changes to the actions on the final 5,120 fresh V1 tasks**. The project default remains the earlier neural release.

## What Forma can do

| Evaluation | Result | Interpretation |
|---|---:|---|
| [Fresh V1, paired](autonomous/general/scores.json) | 2,433 / 5,120 (47.52%) | The previous policy got the identical answers. Random choice averages 12.5%. |
| Original V1 panel | 614 / 1,280 (47.97%) | Reused during development |
| [Earlier V1 release](../coordinate-v1/README.md) | 4,875 / 10,240 (47.61%) | Different fresh tasks. The score difference does not measure a regression. |
| Alternate rules and goals | 385 / 1,280 (30.08%) | No change |
| NumPy operations | 609 / 1,147 (53.10%) | Five ineligible draws. These are choice problems. |
| [V2 repository issues](../inquest-v1/README.md) | 0 / 72 original, 0 / 96 new | Last separate repair solver. Also 0 / 11 on an additional replay. No new V2 run. |

V1 supplies 32 examples and eight candidate actions. The task is to select the one that meets two hidden requirements. The earlier hybrid used search and belongs to a different comparison. V2 supplies issue text and repository files and requires an independently verified repair. The neural learner has no issue-to-patch interface.

On the final fresh V1 panels the new outcome predictor got **2,663 / 40,960** complete vectors correct, versus **16,665 / 40,960** for the prior prediction system. Using the new predictor directly with the existing judgment heads scored only 1,257 / 5,120 actions. The protective decision rule kept the earlier choices. This is the central failure of transfer. The earlier [first trial](general/scores.json) and [second trial](lifetime/general/scores.json) also matched their paired controls, at 2,414 and 2,418 out of 5,120 respectively.

## What changed during practice

The [learner](../../discovery/autonomous_learning.py) consumes completed input and outcome tables. The student masks some measured outcomes, predicts them, updates by gradient descent and rehearses a sample of earlier training contexts. The [generator](../../discovery/growing_basis.py) learns weights and activation curves specific to a context. Its newly generated coordinates can become inputs to the next layer. The [growth rule](../../discovery/online_basis.py) adds capacity when pre-update error stalls. The [adaptive optimizer](../../discovery/adaptive_basis.py) preserves earlier optimizer state and allows the whole representation to change.

The [eight-phase trial](autonomous/log.json) used 10,326 practice contexts and 1,354 separate release checks. It restarted at every phase, with the same masking and replay history as the previous experiment. The model started at three layers, grew at steps 400 and 800 and reached its budget of five. Each phase trained for 120 batches. A better average log loss and more exact predictions were required to promote the predictor. An action change needed a gain and zero lost successes on all retained checks. Eight predictor updates passed. Only the third review promoted an action model. A rejection keeps the student available for future learning.

| [Fresh synthetic outcomes](autonomous/check/scores.json) | Entire eight-bit vectors correct out of 12,288 |
|---|---:|
| Original deployed predictor | 7,584 (61.72%) |
| After first phase | 7,840 (63.80%) |
| After eight phases | 9,455 (76.94%) |
| Disable reuse of the learned coordinates at inference | 8,692 (70.74%) |
| Start with one layer and grow to three | 8,312 (67.64%) |
| Keep three layers from the beginning | 9,365 (76.21%) |

The final predictor gained 1,938 and lost 323 correct outcomes relative to the first phase. On the last phase alone it gained 477 and lost 432. The advantage over fixed capacity was 0.73 points, negligible under the one-point threshold. The paired 95% resampling interval by context was 0.33 to 1.14 points. Compared with prior actions the new policy gained two and lost zero on 1,536 synthetic contexts. These contexts can have multiple or zero acceptable choices.

The [first continuous run](lifetime/check/scores.json) and [capacity controls](lifetime/comparison/scores.json) motivated starting with three layers. Earlier [frozen growth](transfer/scores.json) and [joint retraining](adaptive-transfer/scores.json) on other generators also failed to beat their fixed-capacity controls. With a new input width, joint retraining scored 1,831 / 10,207 and the fixed model scored 1,994. [Learned feature measurements](geometry.json) show nonlinear dependencies but provide no evidence of an unrestricted mathematical language.

## Can Forma go beyond the supplied features?

The [raw graph model](../../discovery/raw_graph.py) learns messages along the table's signed edges. It gets no hand-written list of correlations or intermediate operations. It still has a human-designed graph, update equations, training loss and resource limit. On [fresh examples](graph/check/scores.json) its early and final scores were 2,449 and 3,109 out of 6,144. Resetting the exchanged state between layers reduced it to 1,598. The feature generator reached 4,758. With new rules and widths, the graph got 828 / 6,122 (13.53%) and the generator got 1,153 (18.83%). Twenty-two repeated queries were omitted from both.

[Opposite rules](twins/scores.json) expose a limitation. Each input and each input pair had the same association with opposite answers. The main model was at chance on three- and four-input rules. A [learned similarity function](../../discovery/relation_kernel.py) with varied sensor practice scored [8,192 and 8,191 correct out of 8,192](metric/check/scores.json) on the two probes. Each relevant pattern was visible with multiple nuisance patterns.

The [independent shortcut audit](metric/audit/scores.json) rejects the apparent breakthrough. Plain dot-product attention also got 100% in those conditions. With independent inputs the learned similarity model got 50.68% and 49.49%. With two entire relevant combinations missing, it got 10.38% and 23.46%. This is evidence for matching seen configurations. We have no evidence of discovering the underlying higher-order rule. The similarity model stays experimental.

## Continuous practice

The [adaptive teacher](../../discovery/self_practice.py) generates practice, keeps eight additional outcomes per context private, and measures the change in loss on those outcomes after a student update. It adjusts how often it presents simulations of different widths and depths. Checks withheld for deployment give no gradient to the student or the curriculum. The teacher never evaluates a list of candidate answers. A single atomic file saves its sampling state, the student, the optimizer, the replay sample, checks and approved models.

In the [teacher comparison](teacher/scores.json) both students started from identical random weights with 360 batches of 12 contexts. The adaptive teacher chose different lessons after the first update. The fixed control used the same random draws with unchanged distribution parameters. Withholding some contexts reduced the number actually used for gradients. All tests are on separate seeds.

| Whole-vector accuracy | Fixed practice | Adaptive practice | Difference |
|---|---:|---:|---:|
| Practice distribution | 2,020 / 6,144 | 2,051 / 6,144 | +0.50 points |
| Fresh transducers | 4,018 / 6,144 | 4,090 / 6,144 | +1.17 points |
| New rules and widths | 1,064 / 6,129 | 1,101 / 6,129 | +0.60 points |

The [predeclared goal](teacher/protocol.json) was more than one point on both external panels. The teacher missed that goal. The [adaptive run](teacher/adaptive/log.json) promoted three predictors and no action changes. It was a separate student experiment. Its scores do not count as another V1 evaluation. The trials demonstrate automated practice, with no guarantee of monotonic improvement, lossless retention or generalization to real repositories.

### Running an isolated session

From the Forma directory, use Python with PyTorch and the existing local model states. The first command makes a private working copy from the eight-phase snapshot. The second resumes the same session until interrupted. A named session has one writer. No background job is required.

```powershell
python -B -m discovery.self_practice my-session --batches 120
python -B -m discovery.self_practice my-session --continuous
```

Checkpoints are saved every 20 batches, at a review and on normal exit. An interrupt resumes from the last complete save. The release checks and context fingerprints grow with experience. Reviews get slower over time. Practice consumes CPU and uses local synthetic measurements. It cannot infer intended behavior from arbitrary issue text. Use `--cold` only when creating a session with a randomly initialized student.

The [observation interface](../../discovery/basis_runtime.py) also supports external streams. `session("live")` has its own state under `state/live-basis`. Use `session("raw", graph=True)` for the graph student. The trained graph must pass a new review before promotion. `practice` sessions and `live-basis` sessions are separate.

```python
from discovery.basis_runtime import session

def consume(measured_batches):
    model = session("live")
    for event in model.run(measured_batches):
        if event["review"]:
            print(event["review"])
    return model
```

Each batch supplies signed inputs and measured effects, plus optional signed judgments. Use tensors of shape (contexts, observations, channels), at least 12 observations and at least two input channels. Values must be -1 or +1. Use distinct inputs per context. The action review requires at least 40 distinct observations with 12 inputs, eight effects and two judgments. Prediction can train without judgments. Call `predict(x,z,q)` for outcome logits and `choose(x,z,r,q)` for the existing 32-example, eight-choice action interface. Only completed, trusted observations should enter training.

### Verification

The [integrity audit](integrity.json) checks protocol and prediction hashes and disjoint seeds across the release panel and the three fresh V1 trials. It found 25,600 unique fresh seeds. Frozen answers are saved separately before scoring. The mechanisms were known during development. A new random draw tests new instances, and the shifted panels test different rules. Release checks are reused. The independent panel results never update the learner. The studies are single training runs per configuration.

```powershell
python -B -m evaluation.basis_integrity
python -B -m evaluation.autonomous_general grade
python -B -m evaluation.autonomous_check grade
python -B -m evaluation.graph_check grade
python -B -m evaluation.metric_audit grade
python -B -m evaluation.self_practice_trial grade
python -B -m unittest discovery.test_coordinate_runtime discovery.test_continuing discovery.test_continuity_v2 discovery.test_experience_store discovery.test_terminal discovery.test_reviewed_process discovery.test_inquest discovery.test_senses discovery.test_constrained discovery.test_growth discovery.test_delta discovery.test_joint discovery.test_process discovery.test_inductive discovery.test_partial_order discovery.test_learning_engine
```

The test suite passed 102 checks, including restart equivalence after growth, withheld data isolation, changing widths, guard decisions, persistence after failed writes and continuity of the adaptive teacher. Research snapshots and answer files are in the local state directory. Training scripts protect the original runs from overwrite.

**Next acceptance test.** A new learner must predict withheld combinations on unfamiliar rules, beat a fixed control, and change real V1 decisions for the better without losing prior wins. Learning to reproduce a new repository failure from an issue remains a separate V2 requirement.
