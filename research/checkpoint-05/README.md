# Checkpoint 05 · Can Forma learn an interaction?

12 December 2026 · [Research index](../README.md) · [Initial plan](plan.md) · [Follow-up plan](replication-plan.md)

**Decision proposed.** Keep joint operations as candidates. Require evidence that a fitted rule survives new values before relying on it. The strongest observed gains concentrated in four sites. More flexible rules also learned accidental patterns.

## The question

If only x matters, the same x must always give the same answer. The same holds for v. We selected sites where training examples contradicted both explanations. This rules out either input alone as a complete deterministic explanation on those observations. It leaves open simple additive effects, hidden state and genuine interactions.

At each site x is the original string and v is the value substituted for a helper result. The target is the final caller result. Our interpreter replays modified calls and checks successful unmodified calls against the archive. We never supplied source, names, original final answers or original helper returns to the exact-output learners. Original results enter the separate change evaluation.

The first run used archive positions 320–383. The repeat used 384–447. These are different calls in a previously studied archive. Each run used up to 12 distinct returns from the first 32 calls. We reserved the last third with a minimum of two when at least four values existed. Among the remaining values we hid every fourth combination by index. The hidden-combination test requires both factors to have supported training observations. Later calls test familiar and reserved substitutions separately. A reserved value may have occurred naturally in the caller. Each site learns independently. Families link packages by scope and shared normalized function body.

## What we supplied

- **Single** chooses one field, a constant, an affix, length, reversal or a simple edge edit.
- **Memory** reuses the [previous learner](../checkpoint-04/score.py) with per-replacement rules and a pooled fallback.
- **Gate** learns one binary split on a field's value, length, type or edge character. Each side predicts from the other field. Each side needs two hits and the split must improve training by two.
- **Joint** adds concatenation, equality and slices indexed by the other field's length or numeric value, with offsets of zero or one in either direction. A joint expression must beat the best single-field training score.
- **Two slices**, added after the first results, learns which field comes first and how much to cut from one edge of each field before joining. The search permits zero through five characters and requires at least two additional training hits. We also added the same trims without joining as a control.

All predictors use the recorded type tags. Python string indexing can differ from JavaScript on Unicode. Counts reflect the implementation. This is selection and composition inside a human-designed language. The learner did not invent the primitives.

## Results

The first grid yielded 690 sites. Training showed both dependencies at 100 sites from 40 families. Only 55 of these sites had enough distinct replacements for the hardest test.

| Exact answers on these sites | Hidden combinations / 3,925 | Later calls, familiar values / 15,912 | Later calls, reserved values / 6,324 |
|---|---:|---:|---:|
| Single | 1,882 | 7,469 | 2,771 |
| Memory | 2,107 | 8,509 | 2,771 |
| Gate | 2,134 | 8,152 | 2,769 |
| Joint | 1,982 | 7,903 | 2,868 |
| Joint with caller inputs shuffled | 1,567 | 6,315 | 2,229 |
| Two slices | 2,008 | 7,847 | 2,840 |

Four unsupported answers in the last column count as failures. Joint reached 45.35% versus 43.82% for single. On the 4,834 supported outputs absent from training, joint recovered 1,428 versus 1,317. Across all sites with reserved values, including easier sites, memory led with 56,036 of 72,973 versus 55,093 for joint.

For pairs of substitutions where both differ from the original helper value and only one changes the final answer, joint ranked 120 correctly and tied 427 on the hardest dual subset. Single, memory and gate tied all 547. Half credit gives joint 61.0%, with only 21.9% coverage if ties mean abstention. Pairs share calls and sites. They are correlated.

### Repeat with independent fitting on later inputs

The complete repeat had 682 sites, 106 with both dependencies and 68 with both dependencies and reserved values. On 7,928 hard cases across 27 families, single scored 4,150, memory 4,162, gate 4,150 and joint 4,245. This includes 23 unsupported cases. The same four sites from three families accounted for the entire joint gain in both runs.

| Site | First gain | Repeat gain |
|---|---:|---:|
| nameWithoutExt | 23 | 6 |
| joinUrlPath | 29 | 39 |
| withoutEndSlash | 29 | 41 |
| capitalizeFirst | 16 | 9 |

The expanded single-field control scored 2,777 and 4,135. Adding those trims to joint left both joint totals unchanged. The two-slice search lost 28 answers on the first grid and gained 52 on the second. The first grid informed the follow-up. Neither run establishes generality across new projects.

### Freeze the rules instead of refitting

An exploratory test carried the first grid's rules unchanged to all second-grid calls at matching sites. We removed any input or replacement seen during fitting. On 34,714 substitutions at 61 sites, single got 15,019 right, gate 14,898, joint 15,322 and two slices 15,349. Eleven unsupported cases remained misses. The extra 27 answers from composing slices conceal a gain of 133 at capitalizeFirst and losses of 66 at camelCase and 40 at createIdFromSentence.

The learned rule for capitalizeFirst was **v followed by x with its first character removed**. It predicted 182 of 448 cases correctly. With input `| node_modules % Bar` and replacement `N`, the interpreter returned `| Node_modules % Bar`. The output retained the leading punctuation and space.

We then used multiple observed outputs per call to locate a common replaced span retrospectively. All 64 calls at this site admitted one unique span, with six different starting positions. The most common training position and width worked on 26 of 64. Across 17 sites with at least four training witnesses, 441 of 1,038 calls admitted a unique span. Of these 292 simply replaced the full input. Only two sites showed variation in distance from both ends. This diagnostic uses answers and provides no prediction capability by itself.

## Mathematical control

For a synthetic quadratic target, let D be the difference of the effect of changing v at two different x values. Any additive predictor f(x) + g(v) forces D = 0. A term c x v contributes c times the change in x times the change in v. This gives a direct test of the additive assumption for numeric outputs.

We drew 100 coefficient sets with nonzero interaction. Least squares on 1, x, v, x² and v² solved zero of 100 functions on a new range. Including x v recovered all 100 coefficient sets after rounding and all 10,000 test values within 1e−7. Both bases missed all 100 tests for x²v. This verifies the control and shows how much the supplied basis determines success. It provides no evidence of autonomous basis discovery.

## What to test next

I would test whether a learner can discover *where* an operation applies from contrasting executions. Predict the affected span before seeing the target, then perform the edit. Compare fixed left and right offsets, whole-input replacement and a learned position rule. Hold out entire patterns of surrounding text. Count wrong locations even if the final string happens to match. The small number of moving spans makes this archive inadequate as the sole benchmark. Keep the question open beyond strings by testing positions in sequences and nodes in small program trees.

## Reproduce

From the workspace root use Python, NumPy and scikit-learn. The optional collectors require the original archive paths and Node with permission support. Collection took 45.84 and 46.88 seconds. Main scoring took 7.3 seconds. No speed comparison with other systems was attempted.

~~~powershell
$dir = 'Forma-research/checkpoint-05'
python -B "$dir/collect.py"
python -B "$dir/repeat.py"
python -B "$dir/evaluate.py"
python -B "$dir/compose.py"
python -B "$dir/transfer.py"
python -B "$dir/location.py"
python -B "$dir/control.py"
~~~

The first two commands regenerate the saved grids. [Main results](results.txt) list hits, total, missing, novel hits, novel total, ranking points, contrasts, ties and family wins/losses versus single. [Complete repeat](compose-results.txt) · [Frozen rules](transfer-results.txt) · [Span audit](location-results.txt) · [Numeric control](control-results.txt) · [Rules](rules.py) · [First collector](collection.txt) · [Repeat collector](repeat-log.txt)
