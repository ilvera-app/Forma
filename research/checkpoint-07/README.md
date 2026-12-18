# Checkpoint 07 · Was the learner given a fair test?

12 December 2026 · [Protocol](plan.md) · [Objective comparison](training-note.md) · [Previous checkpoint](../checkpoint-06/README.md)

**Decision proposed.** Keep learned representations in contention. More observations improved both the base learner and the version that can add dimensions. The added mechanism has yet to earn its cost. Give the next experiment a fixed evidence budget and test whether Forma can choose examples more useful than a diverse random sample.

## A harder benchmark

We took archive positions 448–479 for a new intervention grid. At each direct helper site the interpreter substituted up to 16 different return values into a caller. The task is to predict whether the caller's final answer changes. We checked successful unmodified replays against the original archive. The artificial substitutions are interpreter results. This measures consequence prediction in a familiar archive, with no claims about generating complete code.

We excluded restorations of the original helper value, unavailable results and any replacement in either earlier training pool at that site. There were 13 unsupported candidate outputs after matching and replacement filtering, before final size eligibility. We required 256 usable training observations and eight test observations per site. The same test cases were used at every training size. No test outcome chose a model or training budget. The earlier archive and checkpoints informed the design.

- All 623 eligible sites across 117 families contributed 262,612 test outcomes.
- The diagnostic difficult subset contains 110 sites in 37 families with both outcomes during testing, covering 44,862 decisions. This is a retrospective subgroup, unavailable to the learner.
- The stricter ranking task compares two different substitutions within the same call where only one changes the answer. There were 26,898 such pairs at 77 sites across **29 families**. Repeated pairs share calls. Their count greatly overstates the number of independent tests.

Average squared probability error within each site, then average sites within families and families equally. Lower is better. Ranking uses the same averaging, with half credit for ties. Ranges below resample paired family differences 5,000 times and give the 2.5th and 97.5th percentiles. They describe this sample. Shared training folds, a single archive and exploratory comparisons limit inference.

## Did additional practice matter?

| Training cases per site | Linear error, all | Linear error, difficult | Loop error, difficult | Tree ensemble error, difficult | Linear contrast ranking |
|---:|---:|---:|---:|---:|---:|
| 8 | .01372 | .09159 | .09641 | .08961 | 54.3% |
| 32 | .01188 | .08034 | .08038 | .08020 | 59.5% |
| 128 | .01079 | .07265 | .07265 | .07221 | 67.1% |
| 256 | .01024 | .06875 | .06882 | .06835 | 71.5% |

With eight examples only 38 of the 110 difficult sites had demonstrated both possible outcomes. At 256 this rose to 90. Even the largest main budget left 20 sites without an example of one outcome. This is a concrete reason to investigate which experiences Forma requests.

**Training size and method answer different questions.** The Checkpoint 06 teacher proposes quadratic coordinates from residuals. Its judge can decline all of them. At 128 examples it did so in all five folds. At 256 it kept two in one fold and none elsewhere. The 256-case difference against linear was +.000062 error, with a paired family range from −.000001 to +.000180. Most comparisons were therefore between identical readers. This is weak evidence about the potential of a differently trained representation.

In the difficult subset at 256, selecting ridge regularization on other families reached .06825 and the tree ensemble .06835. Their differences from linear both had ranges spanning zero. Adding 96 hashed character counts reached .07175. A direct pairwise learner trained on within-call differences scored 70.5% on ranking versus 71.5% for linear, with a difference range of −5.5 to +2.9 percentage points. It falls back to linear when no training contrasts exist. The pairwise scores are uncalibrated and their raw squared errors in trial.json must be ignored. These results test particular objectives and representations.

### Repetition, variety and limits

[Follow-up design](robustness-plan.md). Ten new random draws with the linear learner gave a mean difficult-site loss of .09719 at eight observations and .06968 at 256. The improvement held in every draw. The paired range for the reduction was .01820 to .03764. Ranking rose from 55.3% to 69.4% on average. These are repeated draws from the same grids.

The first diversity check also varied which calls the learner saw. The stronger repeat used **the same 32 calls and exactly 64 labels** in both conditions. At each site, one learner saw two fixed eligible substitutions throughout. The other saw two randomly chosen eligible substitutions per call. Across ten draws the latter reduced family mean loss from .08956 to .07922, an 11.5% relative reduction. The range for the reduction was .00421 to .01797. Twenty-one families improved, thirteen worsened and three tied. Ranking rose from 59.2% to 61.8%, with one draw going the other way.

An exploratory extension kept 102 difficult sites in 33 families with at least 1,024 available examples. Over ten draws, linear loss was .07421, .07204, .07091 and .07002 at 128, 256, 512 and 1,024 examples respectively. The last doubling reduced loss by .00089 with a range of .00029 to .00181. Ranking at 1,024 was 72.2% across 25 families. Its last increase was uncertain. This extension only measures the linear reader. It cannot settle the data requirements of the teacher, which also needs independent training families.

## Which response should Forma choose?

At 32 support observations, the learner can keep its linear forecast, access additional hashed character information, switch to a tree ensemble on the same summary, obtain 96 additional labels, or decline. Each additional option costs .002 beyond the base prediction. Declining costs .10. These are illustrative units of squared error per decision. In a live system, evidence may be reused across decisions and operations have different costs. Here all actions are simulated offline with the same test observations.

For each family fold we trained an ensemble to predict the four forecast losses using only the original summary, current probability, neighborhood distances and evidence about its 32 observations. Its training examples were earlier deployments from the first Checkpoint 05 grid to the second, in other families. A simulated action can switch models, but the menu of models is human-supplied. The learner did not invent this menu or diagnose causes directly.

| Response | Cost-adjusted loss, all | Difficult loss | Difficult coverage |
|---|---:|---:|---:|
| Always answer from 32 | .01188 | .08034 | 100% |
| Always read more detail | .01517 | .08874 | 100% |
| Always switch to trees | .01381 | .08220 | 100% |
| Always use 128 labels | .01279 | .07465 | 100% |
| Uniform random forecast action | .01341 | .08148 | 100% |
| Learned choice, forced to answer | .01128 | .07750 | 100% |
| Learned choice, allowed to decline | .00808 | .05529 | 72.4% |
| Same risk predictor, stay or decline only | .00817 | .05611 | 70.5% |
| Simple uncertainty threshold, exploratory | .00742 | .05279 | 73.6% |

Coverage is averaged by family and site. The main policy declined 10,861 of 44,862 difficult queries by raw count. It kept the original answer 27,883 times, read more detail 236 times, switched readers 1,900 times and requested more examples 3,982 times. It beat declining at random at identical coverage per site. The difference from the learned stay-or-decline alternative was −.00082 on difficult families, with range −.00236 to +.00027. Much of the gain is explainable by selective answering.

A simpler comparison uses p(1−p) as expected squared error when the estimated probability p is correct. Decline if this quantity exceeds .10. It beat the main policy overall. On difficult sites the policy minus threshold difference was +.00250 with range −.00015 to +.00623. Prices matter. With free actions the learned stay-or-decline alternative scored .05611 and more-or-decline scored .05310 on difficult sites. At an abstention price of .20 the main policy answered 93.4% there.

**Hidden-information control.** Duplicate each decision with two indistinguishable states that require opposite answers. Retain the same action forecasts. Squared loss averages at least .25 for any answer, so declining at .10 is optimal. The policy still answered 95.4% by raw count, with mean cost .480. This deliberately shifts the outcome distribution without warning. The policy cannot identify which of two identical states it occupies. Detecting the shift itself requires new evidence. This does not measure a trained ability to reason about impossibility.

## Did we train the decision maker well enough?

[Follow-up design](policy-plan.md). The simpler threshold motivated a second target. Subtract p(1−p) from each observed action loss before training, then add it back to the predicted corrections. Compare with directly predicting each loss. Use identical nested subsets of training families per fold, without new test observations.

| Training families per fold | Direct loss, difficult | Correction loss, difficult | Direct loss, all | Correction loss, all |
|---|---:|---:|---:|---:|
| 9–10 | .08075 | .06121 | .01411 | .01053 |
| 29–33 | .06277 | .05874 | .00915 | .00907 |
| 87–99 | .05529 | .05319 | .00808 | .00776 |
| Simple threshold reference | .05279 | .05279 | .00742 | .00742 |

The full correction learner and the threshold both answered about 73.6% of difficult cases under family averaging. The difference in cost was +.00040, with range −.00098 to +.00186. Across all families the threshold still led by .00034, with range +.00007 to +.00069 for correction minus threshold. The method improved with more families and a different target. We used one nested draw per fold, and family composition changed with sample size. We cannot infer where scaling stops, claim the methods are equivalent or promise a crossover.

This is why the next test needs new independent families. Keep the simple threshold, current correction learner, diverse random sampling and a fixed evidence budget as competitors. Measure which *next observation* changes a decision, then test on values and families excluded from both fitting and model choice. Separate new calls, new replacement values and independent projects. The present archive has no untouched positions left in this protocol.

## Reproduce and inspect

Use Python with NumPy and scikit-learn in this directory. The optional collector needs the original archive paths and Node with permission support. The saved grid is sufficient alongside previous checkpoint data and code. Generate the local cache with data.py before running trials. It is a temporary Python pickle of approximately 641 MB. Only load a cache you generated yourself.

~~~powershell
python -B data.py
python -B trial.py
python -B report.py
python -B actions.py
python -B action_report.py
python -B robust.py
python -B extend.py
python -B checks.py
python -B policy_curve.py
~~~

Collection took 38.75 seconds, preparation 11.6, the main trial 22.8, the action trial 21.7 and the policy scaling comparison 50.9 on this machine. These experiments match observations. They do not match compute or establish deployment latency. The optimized teacher solves ridge in the smaller sample space. We checked one 32-example fold against the original implementation. The projection matrices differed by 1.5 × 10⁻¹⁴.

[Main results](summary.txt) · [Trial code](trial.py) · [Collection](collection.txt) · [Eligibility](data-log.txt) · [Repeated draws](robust-results.txt) · [Larger budgets](extend-results.txt) · [Actions](action-summary.txt) · [Blind control](actions-log.txt) · [Uncertainty checks](checks-results.txt) · [Decision training curves](policy-results.txt)

In summary.txt, the four model columns are overall Brier loss, difficult-site loss, contrast rank and tie fraction. Deltas are followed by the resampling bounds and counts of lower and higher family scores. Results are descriptive and the exploratory follow-ups reused the same held-out calls.

