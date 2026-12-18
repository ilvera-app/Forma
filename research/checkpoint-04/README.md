# Checkpoint 04 · Can Forma discover when context matters?

12 December 2026 · [Plan](plan.md) · [Previous checkpoint](../checkpoint-03/README.md)

**Recommendation.** Keep a record of what changed when one factor was held fixed. This detected useful dependencies on later calls. The experiment gives little reason to build a complex attention mechanism yet. The main failure is predicting how two factors work together.

## What we measured

Write Y(x,v) for the result of a caller on input x when the value returned by a helper is replaced with v. For each site build a grid of calls and replacements. Mark two independent observations.

- A replacement matters somewhere if Y(x,a) differs from Y(x,b) for a fixed x.
- Something else about the call matters somewhere if Y(x,a) differs from Y(z,a) for a fixed a.

Keep the two calls as evidence. Lack of a witness leaves dependence unresolved. The second observation cannot identify which variable caused the change. Seeing both effects does not establish that the effects interact.

We used the existing restricted interpreter on 64 calls per function from archive positions 240–303. We checked successful unmodified results against archived JavaScript outputs. The interventions are interpreter results. Repeated helper executions, unsupported types and unobserved branches limit coverage. Of 2,700 candidates, 662 sites had at least 12 eligible training calls and two distinct helper values in the first 24 calls. We crossed the first two values with training calls. We tested on the next 40 calls where possible. 588 sites had a third and fourth value to test together. Those values were previously observed as natural helper results but never fitted as substitutions. Thirty sites with just one additional value were excluded from the new pair comparison. No family was new relative to Checkpoint 02 under its grouping rule. Each site was fitted independently.

## Can we tell when the rest of the call matters?

Exploratory comparison of the two training witnesses with the same tests on later calls and the two reserved values, across 588 sites.

| Observed variation | Seen in both grids | Only training | Only later | Neither |
|---|---:|---:|---:|---:|
| Replacement | 484 | 17 | 8 | 79 |
| Rest of call | 57 | 7 | 3 | 521 |
| Both | 23 | 17 | 6 | 542 |

Training identified 57 of the 60 sites with later context variation. Seven other flags did not repeat. This is a simple test we supplied. Forma has yet to discover the test or its representation independently. The grid with two reserved values is a narrow reference. A training witness remains evidence even when a later grid shows no variation.

## Which specific value should it read?

The available fields were the original input, original helper result and first observed primitive returns from earlier direct helpers. Only 153 sites had a varying earlier helper field available. Local variables and hidden state were outside this view. The predictor votes for a constant, copying a field or adding fixed text around its contents. It can specialize by familiar replacement. For unseen replacements it uses the pooled rule. No function names, site IDs or target outputs are features. The original final answer is used only to score change or define training labels for the tree.

The selector fits on roughly two thirds of the training calls, ranks columns on the remainder, then breaks ties by minimizing conflicting training answers grouped by replacement and column value. Remaining ties favor earlier columns. All models refit on the training grid. The all-fields model can choose among all supplied fields, though each output rule reads at most one field. That constraint prevents many combinations by construction.

| Fields available | Exact on familiar replacements / 52,120 | Exact on reserved replacements / 46,286 |
|---|---:|---:|
| Input only | 28,422 | 6,150 |
| Replacement only | 47,104 | 29,903 |
| Replacement and input | 48,859 | 31,034 |
| Replacement and random varying field | 48,539 | 30,778 |
| Replacement and selected field | 49,169 | 31,088 |
| Same selection with calls shuffled | 46,932 | 29,817 |
| All recorded varying fields and replacement | 49,217 | 31,090 |

Unsupported outputs count as misses, including 44 familiar tests. On reserved outputs absent from training the selected model got 26,245 of 41,206 right. Copying the replacement verbatim already got 23,926 of all 46,286 tests right. The all-fields learner got only **671 of 2,140** right on the 29 sites with both kinds of later variation.

**Order audit.** The input won 649 of 662 selections. Reversing the list changed 597 selections and left aggregate reserved hits unchanged. Across 588 sites, selection improved on input at two sites, tied at the rest and gained 54 answers. Even choosing the best column or dropping context with hindsight reached only 31,210. Averaging over all random field choices gave 30,685.6 expected hits. The evidence supports useful context in some cases and gives weak support for this selector.

**Hard contrasts.** On 240 reserved pairs where just one answer changed, the selected model ranked correctly 61.0% with ties worth half. A separate depth-five decision tree using type, length, missingness and equality scored 74.0%. Excluding pairs where either substitution restored the original helper value left 114 contrasts. Both methods tied on every one. Only seven sites from six packages contributed, with 109 contrasts from three sites. These are repeated calls, not 114 independent problems. For example, isNumber received m and w during fitting and later 1 and h. The caller returned true for 1 and false for h. Length alone could not distinguish them. Abstaining on every tie leaves zero coverage here. The tree only predicts change, so its exact-value column in the log is a placeholder.

## What should Forma spend observations on?

[Exploratory follow-up plan](budget-plan.md). On 486 sites with ten distinct values and all 24 initial calls, compare 48 substitutions in two arrangements. Keep the third and fourth values reserved throughout. This counts substituted calls only. Both designs have access to the initial pool of natural values.

| Design | Exact / 38,838 | Exact where both varied / 960 |
|---|---:|---:|
| Two replacements across 24 calls | 26,570 | 362 |
| Eight replacements across six calls | 28,714 | 362 |

The first two replacements were often similar. For toFileUrl both contained emoji, while later ones were plain text. Averaging over all 28 pairs of available training values and four offsets for the six calls reduced the advantage from 5.52 to 1.63 percentage points. Eight won at 65 sites, two at 19, with 402 ties. This is exploratory on the same test slice. No general optimal sampling policy follows.

## Decision and next falsification test

Store the observed dependency and its witness separately from any proposed output rule. For the next experiment, allow a rule to read two fields together. Compare a single-field rule, a rule that uses one field to choose what to do with another, and a rule that combines both values. Freeze new crossed cases first. Hold out entire combinations, then hold out values. Report exact answers, ties and per-family wins. Include a control that permutes one field. A gain that survives only on familiar values would be evidence of memorization. No hard-coded number, URL or case predicates should receive credit as discovered intelligence.

## Reproduce

Run from the workspace root with Python, NumPy and scikit-learn. The two collection scripts also require the original archive paths and Node with permission support. Skip collection to reuse saved observations. Checkpoint 02 provides the grouping code and comparison records.

~~~powershell
python -B Forma-research/checkpoint-04/collect.py
python -B Forma-research/checkpoint-04/score.py
python -B Forma-research/checkpoint-04/audit.py
python -B Forma-research/checkpoint-04/collect_budget.py
python -B Forma-research/checkpoint-04/dependency.py
python -B Forma-research/checkpoint-04/rotation.py
~~~

Collection took 37.92 and 38.31 seconds. The instrumented reference substitutions on later calls took about 3.20 seconds. Selection took 0.18 seconds plus 0.06 for fitting and predicting, versus 0.08 seconds for all fields. These Python timings exclude trace collection and scoring. Execution supplies the observations and is required for verification. This is no end-to-end speed comparison. Intermediate helper values were observed directly, never predicted, so this test does not measure intermediate prediction accuracy.

[Collection](collection.txt) · [Main scores](results.txt) · [Order and shortcut audit](audit-results.txt) · [Budget collection](budget-log.txt) · [Dependency counts](dependency-results.txt) · [Rotation audit](rotation-results.txt)
