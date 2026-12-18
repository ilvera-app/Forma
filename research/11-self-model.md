# Can Forma use its world model to understand itself?

12 December 2026 · [Plan before scoring](self-plan.md) · [Code](self-model.py) · [Results](self-results.txt) · [Diagnostic](self-audit.py) · [Repeat and diagnostic results](self-audit.txt)

**Recommendation.** Represent Forma as an actor in the same histories as users and software. Let different ways of thinking share evidence. Keep open whether they should share all the same learned machinery. A first experiment found no reliable advantage for sharing the predictor.

## What should Forma know about itself?

Start with observable facts about the current version, what it saw, what it ignored, which assumptions it used, where it failed and how much time it spent. The important distinction is between “this is difficult” and “if I change this part of my approach, this particular failure is less likely.” We can challenge the second prediction by trying both methods from the same saved starting point.

[Continuous self-modelling in robotics](https://pubmed.ncbi.nlm.nih.gov/17110570/) demonstrated that a robot could infer aspects of its body from interactions and adapt locomotion. [Haber and colleagues](https://arxiv.org/abs/1802.07442) used a separate predictor of a world model's errors to guide exploration. [SATzilla](https://arxiv.org/abs/1111.2249) selects among solvers using problem characteristics. Each is a precedent for one piece of the proposal.

## A narrow experiment

The archived task asks which of 128 hidden pairs of calls yield the same recorded output. Each function is visible through 28 comparisons among eight earlier outputs. A reader can see which results matched, with no access to values or names. The score is mean squared probability error. Lower is better.

I supplied three alternative calculations. A linear predictor uses the comparisons, a second predicts the fraction of visible pairs that agree, and a third retrieves average answers from matching patterns with smoothing. They are small numerical strategies. A performance model predicts the error each would make. We can check predictions for all three because choosing a reader does not alter the recorded environment.

The shared model uses the same tree partitions for external predictions and three predicted losses. I scaled both blocks to equal total training variance. A competing monitor uses the same ensemble settings with only the loss targets. The world-only comparison uses the 128 external answers alone. The shared model predicts the losses of its available readers. It does not predict errors of its own monitoring head.

We reused the [earlier package split](10-metacognition.md). Readers trained on 3,442 functions. The monitors and comparison world predictor trained on 885 other functions. The 1,037 test functions came from 64 packages excluded from both stages. Masking the hidden test outcomes reproduced the same predictions. We have used this archive before and related implementations may remain. The study does not test free-form programming, learning new algorithms or runtime speed.

| How answers were chosen | Mean error per function | Equal weighting per package |
|---|---:|---:|
| Random reader, expected | 0.05401 | 0.05355 |
| Fixed reader chosen on monitor training set | 0.04846 | 0.04877 |
| Equal average of the three answers | 0.04862 | 0.04814 |
| Shared model chooses by predicted loss | 0.04813 | 0.04878 |
| Separate monitor chooses by predicted loss | 0.04795 | 0.04842 |
| Single linear reader | 0.04762 | 0.04786 |
| Best reader per visible pattern, with hindsight | 0.04539 | 0.04572 |
| Best reader per individual case, with hindsight | 0.04104 | 0.04055 |

Error saved by the shared selector versus the fixed reader was 0.00034. The paired package bootstrap interval was −0.00034 to +0.00106. Against the separate selector the saving was −0.00018 with interval −0.00065 to +0.00026. Both include zero. The shared selector also failed to clearly beat the shuffled-loss control. Reassigning the method labels cyclically produced 0.04875 error. Direct external prediction from the shared model scored 0.05324 against 0.05370 for world-only training, again inconclusive. The intervals reflect 10,000 package resamples of a single fitted run.

## Why predicting difficulty was insufficient

Forecasts of the three readers' losses correlated 0.66–0.73 with actual losses. For the two strongest methods, the predicted difference in loss correlated only 0.071 with the actual difference. A common difficulty can affect both methods while offering little guidance on which to choose.

The shared selector switched away from the fixed method in 701 cases. Predictions improved on 132 and worsened on 569. The gains were sometimes larger than the losses. The mean score conceals how frequently a change hurt.

In the largest group, 641 functions had identical visible evidence. Every output differed from every other output within the eight calls. The shared policy made the same switch throughout the group. It helped 102 and hurt 539.

The first hindsight comparison assigns the single best reader to each of 53 visible patterns, using test answers. The second chooses a reader for each individual function using those same answers. About 59% of the possible improvement from the fixed reader to perfect hindsight is inaccessible to a policy limited to these patterns and three hard choices. This bound applies only to this sample, these readers and the stated information. Neither hindsight result is deployable.

## Could predicting the world suffice?

For a binary outcome with true conditional probability p and proposed forecast a, the expected squared error is

    (a − p)² + p(1 − p)

The second term is the same for all forecasts of that outcome. If an accurate world model knows p, it can rank predictions by their distance to p. This assumes the same information and an outcome unaffected by which forecast is chosen. If p were already known and could be output, it would itself minimise expected squared error.

In a post hoc comparison, choosing the closest reader to the shared model's external predictions scored 0.04789. It agreed with the direct loss selector around 31% of the time. The difference in performance was inconclusive. Choosing the closest reader to the world-only model scored 0.04823.

## Next proposed test

Change the engineer while holding the external project fixed. Give one version access to a complete history and another a compressed history. Vary the verifier's supported operations or the available computation. Hide the consequences from the selector and keep the external evaluator unchanged. Record the version's actual information access, evidence and resource use through a common interface. Avoid a task-specific flag naming the right response.

1. Before trying either version, predict what will change in the answer, proof coverage, failure risk and time.
2. Run both from the same snapshot in isolation. Record where they diverge and whether the change actually helped.
3. Compare a task-only predictor, a predictor using its own process history and one with that history shuffled. Test unfamiliar combinations of project and capability change.
4. Ask whether it learns a remedy that transfers to another project, preserves prior guarantees and costs less than trying both. Audit confident cases independently.

If self-history improves those predictions, it carries information beyond ordinary task difficulty. A learner that can diagnose a changed capability still has to demonstrate repeated, independently verified improvement before we call it recursive self-improvement.

Run `python Forma-research/self-model.py` and `python Forma-research/self-audit.py` with NumPy and scikit-learn. The audit repeats the main test.
