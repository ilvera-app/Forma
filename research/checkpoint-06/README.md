# Checkpoint 06 · Can Forma improve its own representation?

12 December 2026 · [Plan before scoring](plan.md) · [Earlier representation trial](../09-inventing-representations.md) · [Interaction checkpoint](../checkpoint-05/README.md)

**Decision proposed.** Keep a tested representation available while trying a new one. Record what each version could see, what its judge checked and where it failed. Give the learner a way to ask for missing evidence. The software results do not justify adding quadratic feature growth to Forma's core.

## What ran

The student predicts an outcome y from a summary x and any accepted features. Across many tasks, a teacher looks for a shared way to predict the student's errors. The judge tests a proposed change on separate tasks before allowing it into the student's representation. The same validation tasks are consulted up to six times. A final test is kept separate.

Let q(x) contain all products xᵢxⱼ for i ≤ j. Start with no columns in W.

1. For each task fit a linear reader on [1, x, q(x)W] and compute residuals on the fitting examples.
2. Regress the residuals on [1, x, q(x)]. Collect the product coefficients as a row of H. Divide each row by the square root of the number of tasks in its family.
3. Remove directions already tried. Choose a unit vector v maximizing the squared length of Hv. The new coordinate is h(x) = q(x)v.
4. Refit readers on the judge tasks and compare held-out mean squared error with and without h. Keep v if error falls by at least 1% under the implemented strict threshold. Skip further growth if no correction remains. After six attempts at most, freeze W and fit only new task readers.

Humans supplied the observations, products, optimization, test split, thresholds, budget and ability to revert. The learner chose coefficients and which additions survived. This is a bounded representation experiment. It does not show invention of new mathematical primitives or improvement of the learning algorithm itself.

## Controlled trial

Five seeds per condition. For each seed, 40 proposal tasks with 100 fitting examples each, 40 judge tasks and 40 test tasks. A new task has 18 fitting examples and 100 query cases. Ten Gaussian inputs give 55 quadratic products. The shared target combines a linear term with three hidden directions in those products. Private tasks each use their own directions. The cubic target contains a product of three different inputs. In the shift condition the directions change only at test time.

| Mean squared error | Linear | Accepted features | Full products | All attempted directions |
|---|---:|---:|---:|---:|
| Shared | 10.656 | < 0.000001 | 2.908 | < 0.000001 |
| Private | 8.691 | 8.691 | 3.127 | 134.057 |
| Cubic | 2.395 | 2.577 | 1.627 | 391.003 |
| Shift | 10.138 | 21.584 | 3.013 | 21.584 |

On shared tasks, the judge retained three directions in each run. All 200 test tasks had maximum absolute error below 0.000001. Random directions and principal components at the same dimension solved zero. On private tasks the judge rejected all additions, yet the full model was better. On the cubic task one seed accepted a harmful addition. The private and shifted conditions show why unrestricted fitting and validation alone can both fail.

### Did the loop deserve the credit?

**No measurable advantage over one pass in the matched synthetic trial.** We fitted the full quadratic coefficients once per proposal task, extracted all directions together and applied the same sequential judge. All 200 tasks passed. The two projection matrices differed by less than 4 × 10⁻¹⁵ in each run. With full-rank least squares, subtracting a linear prediction changes only the linear coefficients. Subtracting a correction inside the previously tried space changes coefficients that the next projection removes anyway. The shared subspace was useful. Repeating the fit added no new information in this setting.

The initial audit used a different random sequence because it omitted a draw for the unused alternate basis. Both methods selected two directions in one seed and three in the other four. The one-pass solver passed 160 of 200 there. We preserved that trial and repeated with the original random draws. This also shows how a useful dimension can fail the judge on its own.

[Controlled results](synthetic-results.txt) · [Per-seed history](synthetic.json) · [Matched audit](matched.txt) · [Alternate draw and software audit](audit-results.txt)

## Software trial

We used Checkpoint 05's recorded interpreter interventions. The task is to predict whether a substituted helper result changes the final answer. We exclude substitutions that restore the original helper value. The learner sees 24 supplied summaries of the original input, original helper return and replacement. They encode lengths, types and limited equality tests on values and edge characters. No final output is an input. The reader uses ridge regression with penalty one and an unpenalized intercept. Probabilities are clipped to [0,1].

Each site gets 16 to 32 support observations from the first half of the first grid. The judge uses later calls in that grid on other substitutions. Test calls come from the second grid and exclude substitutions in that site's support. Each fold uses three groups of families for proposing, one for judging and one for testing. All 116 families are tested once. Site eligibility uses availability of at least eight test cases. The archive has informed prior design. This measures transfer within the archive.

| Predictor | Family mean Brier error, lower is better | Correct decisions / 418,515 |
|---|---:|---:|
| Linear | 0.0132004 | 411,855 |
| Learned | 0.0133690 | 411,829 |
| One-pass audit | 0.0133925 | Unmeasured |
| Random, matched width | 0.0132037 | 411,844 |
| Principal components, matched width | 0.0132347 | 411,856 |
| Full products | 0.0137166 | 412,045 |
| All attempted directions | 0.0134913 | 411,846 |
| Shallow tree | 0.0158601 | 411,102 |
| Support change frequency | 0.0156432 | 409,322 |

Each site's mean squared probability error receives equal weight within its family. Families receive equal weight. The right column pools individual binary decisions at 0.5. Of 418,515 outcomes, 368,743 changed. Of 630 sites, 547 had a constant support label and only 103 had both labels in testing. Raw accuracy hides how few different decisions the predictor must make.

The judge accepted one feature in each of two folds and none in the other three. Four families improved, five worsened and the rest tied within 1e−10. For isLetter in strfi, error rose from 0.327 to 0.445. On 31,711 pairs at the same call where only one substitution changed the result, learned predictions received 20,089 ranking points versus 20,057.5 for linear and 20,144.5 for random, with half credit for ties. These correlated pairs give no persuasive advantage to the new features.

### Some information has already been lost

Group test outcomes by site and identical x. For a group with a changes and b unchanged outcomes, any fixed binary answer misses at least min(a,b). The minimum sum of squared probability errors is ab/(a+b), attained by predicting a/(a+b). This retrospective lower bound uses the answers.

At 60 sites, 7,634 cases belonged to groups with conflicting answers. At least **2,368 binary errors** are unavoidable given these summaries and fixed site readers. In one isPunctuation group, nine cases changed and nine did not. The family-weighted Brier floor is 0.004702. This explains only part of the observed error. No deterministic transformation solely of x can separate identical x values.

[Software results](software-results.txt) · [Per-site scores and judge history](software.json) · [Collision counts](collision-results.txt)

## Recovery after a change

[Exploratory plan](recovery-plan.md). The same synthetic structure A is followed by B, another B block and the return of A. The schedule for checking is supplied. The chooser never sees the structure label. We retained old models and compared them with linear and full products using freshly labelled monitoring tasks. Each row gives the mean over five seeds on independent queries. Zeroes are rounded.

| Block | Before review | Best available fallback selected by monitoring | After possible retraining |
|---|---:|---:|---:|
| A | 0 | 0 | 0 |
| First B | 15.463 | 3.015 | 0.582 |
| Second B | 0.612 | 0.612 | 0 |
| A returns | 18.237 | 0 | 0 |

All five switched to the full representation when B first arrived. Four adopted a new compact representation immediately. One needed another training round. All five reused the first model when A returned. They failed before receiving fresh evidence. Each review used 12 labelled tasks with 18 support and 100 query observations each. Each extra training round used 40 tasks with 100 fitting observations and 52 further tasks with 18 support and 100 query observations, or 10,136 usable labels. This cost and the noise-free setting matter. The experiment does not show autonomous detection of change in real projects.

[Recovery log](recovery-results.txt)

## What would change the architecture decision?

Test whether the learner can distinguish missing evidence from a poor transformation. At a fixed cost let it choose among rereading part of the original record, requesting another intervention, changing the reader and abstaining. Keep full-detail and fixed-budget random controls. Use the same raw channels across families. Score whether the selected action reduces errors on unseen calls after paying for evidence. Include cases where the missing distinction is intentionally unavailable. The judge should reward an accurate unknown there.

## Reproduce

From this directory with NumPy and scikit-learn, run the commands below. The software and diagnostic scripts depend on the saved Checkpoint 05 grids and previous grouping code. No new package code is executed.

~~~powershell
python -B synthetic.py
python -B software.py
python -B recovery.py
python -B audit.py
python -B -c "from audit import mathcheck; mathcheck(True)"
python -B collision.py
~~~

[Learning loop](loop.py) · [Synthetic trials](synthetic.py) · [Software trials](software.py) · [One-pass audit](audit.py) · [Recovery](recovery.py) · [Information bound](collision.py)

The main synthetic run took 3.75 seconds, software 28.1 seconds and recovery 2.03 seconds locally. These are elapsed times for different experiments, not inference speed measurements.
