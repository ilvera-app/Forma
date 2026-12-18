# Learning coordinates from unfamiliar measurements

16 December 2026 · [Portable demonstration](dimension-demo.zip) · [Prediction API](../../discovery/dimension_engine.py) · [Acquisition API](../../discovery/inquiry_map.py) · [Previous study](../possible/README.md)

**Decision** — Keep the learned encoder and evidence collection as experimental components. The strongest result is recovery of hidden numerical factors in a controlled measurement system. The end-to-end benchmark did not establish a reliable increase in prediction quality over a tuned kernel. No change was promoted to the editor, previous world model or permanent patch policy.

## What Forma can now do

Given matched before-and-after observations, Forma can estimate the number of independent dimensions, learn a nonlinear change of coordinates, identify a useful experiment, reject weak evidence and fit a predictor. A saved predictor replays without a new search. The seven objectives appear in a single workflow, with separate tests for what each contributes.

| Objective | Implementation | Limitation |
|---|---|---|
| Prediction | Compare a direct kernel, a kernel on inferred coordinates, an expression and an expression with a learned residual | One real output, numerical arrays only |
| Compression | Save a short expression or a fitted map and its predictor | Kernel predictors retain support examples |
| Intervention | Sample four anonymous experiment modes and concentrate observations on one | The environment supplies safe resets and possible experiments |
| Representation invention | Estimate intrinsic rank, learn a nonlinear map, extract directions and compose numerical expressions | The search space and optimization objectives are supplied |
| Self-correction | Check repeatability on fresh changes, fall back to raw inputs and compare predictors on held-out examples | Support is a heuristic. It can accept a wrong model |
| Transfer | Use one frozen neural estimator of expression reliability trained on 51 datasets | Its additional benefit is unproven |
| Efficiency | Persist only the chosen predictor and re-evaluate it in batches | Search, calibration and validation are still expensive |

### What the learner actually invents

A sequence of readings has no named factors. A trainable per-sensor mapping combines smooth nonlinear functions. A singular value gap estimates the effective rank from observed differences. The optimizer minimizes the variance outside that rank after normalization, with a penalty on large coefficients. This gives a low-dimensional space whose orientation is still ambiguous.

If an intervention usually changes one independent variable, the same direction should appear repeatedly, even if its sign or magnitude varies. Clusters of repeated directions define a new basis. A pseudoinverse turns sensor readings into coordinates. The system learns continuous coefficients and numerical axes. It does not receive their identities, the mixing matrix or the correct number of factors.

The search also grows expressions using arithmetic, powers, logs, trigonometric functions, residual fitting and output transformations. On one held-out physics dataset, feynman_test_7, the saved expression reduces to

~~~text
sqrt(abs(8.37758040957 * x0 * x2 - (x1 / x4) * (x3 / x4) * x3))
~~~

The maximum tested claim here is prediction. That expression achieved about 1.1 × 10⁻¹⁵ normalized error on a reserved range. Its fitted coefficient and composition came from examples. The operator vocabulary, scoring rules, clipping, search depth and sparse-change assumption are human-designed. The experiment cannot establish a unique true equation, physical meaning or open-ended primitive invention.

## 1. Does composing representations help?

[Protocol](protocol.json) · [Data hashes](inventory.json) · [Prediction lock](lock.json) · [Detailed results](scores.json) · [Search implementation](../../discovery/dimensions.py)

The [Penn Machine Learning Benchmarks repository](https://github.com/EpistasisLab/pmlb) supplied all 119 Feynman datasets and eight additional datasets. The owner downloaded up to the first 3,000 rows per file and retained the numerical data. No formula metadata entered learning. Input columns were randomly permuted. Only the 51 volume I tasks trained the 24- and 12-unit hidden-layer neural selector. Five draws per training task yielded 19,718 candidate-level training examples. The other 68 physics tasks and eight separate controls were reserved for evaluation. Dataset separation does not rule out related equations across volumes.

The learner receives 60 labels and requests 20 more from a pool of 160. Random and active arms have equal label budgets. Search uses 60 rows after acquisition and checks alternatives on 20. The initial hypothesis can survive if it beats the new candidate on ten fresh observations. Apparent errors on internal validation data are selection signals only. The upper quarter of one input is reserved for extrapolation. A separate set comes from within the observed range. Error is root mean squared error divided by the standard deviation of the corresponding test targets. Smaller is better.

| Extrapolation on 68 tasks | At most 0.01 | At most 0.000001 | Median error |
|---|---:|---:|---:|
| Linear and transformed fits, active | 22 | 21 | 0.1185 |
| One round of expressions, active | 24 | 22 | 0.0843 |
| Recursive search, active | 32 | 26 | 0.0291 |
| Recursive with neural ranking, active | 32 | 26 | 0.0291 |
| Full revision, active | 32 | 27 | 0.0291 |
| Full revision, random observations | 31 | 26 | 0.0169 |
| Cubic ridge, active | 6 | 5 | 0.3047 |
| Tuned radial kernel, active | 4 | 0 | 0.2719 |
| ExtraTrees, active | 0 | 0 | 0.5492 |

The full method gained 11.8 percentage points over shallow search with a paired dataset bootstrap interval from +4.4 to +20.6 points. Within range it met the 0.01 criterion on 35/68. The revised method improved 20 extrapolation errors over the initial model and worsened 11 by more than 10⁻⁸. The active strategy had a worse median than random. None of the eight additional regression datasets reached 0.01 with the full method. This is a local small-sample experiment, independent of any official symbolic regression leaderboard. No established symbolic regression package was included as a comparator.

The median selected expression used 16 counted nodes and 207.5 serialized bytes including scale and center. The median original 80-row numerical matrix occupied 3,200 bytes. This is a lossy predictor, with no reconstruction of individual experiences. Median active search and selection took 130 ms. Replay on a batch of 512 inputs took 0.086 ms. Timing excludes the comparator fits and loading. Search and prediction perform different work.

## 2. Can it discover the inputs themselves?

[Linear trial](sensors/scores.json) · [Nonlinear trial](nonlinear/scores.json) · [Stress trial](stress/scores.json) · [Calibration](../../discovery/manifold.py)

The owner selected all 123 public [SciPy special functions](https://docs.scipy.org/doc/scipy/reference/special.html) implemented as NumPy ufuncs with two through five double inputs and one double output on the installed build. Eighteen failed the finite and magnitude criteria on the sampled domain. Two had negligible variation. Exclusions depend on the sampled outputs and are listed in the ledgers. All 103 eligible functions count. Arguments were sampled between 0.1 and 0.9, with the upper quarter of the first argument held back. Synthetic sensors mixed these arguments into eight noisy readings. This tests identification of numerical behavior. No code, documentation or bug report was given to the learner.

* In the linear trial, two batches of 80 unlabeled event pairs represented earlier and current layouts. 52 layouts changed. All 103 current encoders recovered the argument count with a unique dominant direction per coordinate and over 98% of each coordinate's absolute loading on its matched factor. The expression predictor's median error was 0.164, compared with 0.257 using principal components, 0.243 after breaking pairings and 0.075 using the raw kernel. Recovered axes alone were insufficient.
* Fresh seeds introduced different nonlinearities per sensor. The owner reserved 160 separate factor vectors to check recovery. Every factor had to map uniquely to a learned coordinate with absolute Pearson correlation above 0.995. Calibration recovered 101/103 systems against 19/103 for the earlier linear method. This metric differs from the loading test. It allows permutations, sign, offset and scaling differences.
* As a separate transfer test, 14 Strogatz datasets from PMLB represented seven paired systems. No labels from these datasets were used to train the neural selector. Sensor calibration on these datasets used resampled training inputs, including artificial combinations outside the natural trajectories. It recovered 8/14 against 0/14. Median predictive error was 1.013 for the combined policy and 0.934 for the raw kernel. Both met 0.1 on just two datasets.

A synthetic stress test checked every axis on held-out samples in 48 cases per condition. A successful encoder must recover the correct count and match each axis uniquely above 0.995. The same seeds link conditions. These are repeated measurements, not 480 independent environments.

| Condition | Linear | Nonlinear |
|---|---:|---:|
| Three factors | 4 | 47 |
| Six factors | 2 | 46 |
| Ten factors | 2 | 40 |
| Increased noise | 0 | 42 |
| Sensor offsets | 0 | 15 |
| All factors change at once | 0 | 0 |
| Shuffled pairs | 0 | 0 |
| Only 20 pairs | 4 | 39 |
| New sinusoidal distortion | 1 | 39 |
| Linear measurements | 48 | 48 |

## 3. Can it find evidence when the initial representation is wrong?

[First test](inquiry/scores.json) · [Stronger comparison](allocation/scores.json) · [Decision rule](../../discovery/inquiry_map.py)

The revised code centers readings, adds asymmetric terms and tries four unnamed observation modes. Each first receives 12 pairs. Recurring parallel changes in multiple directions raise the score. The leading mode gets the remaining 72 pairs. A fresh confirmation score above 0.5 allows use of the learned coordinates. The implementation supplies the score and threshold. The method discovers which mode is useful. One mode yields mostly isolated changes in informative cases. The negative control removes it entirely.

In the first study, 182/192 informative cases recovered all coordinates and 181 passed the support check. One of 64 impossible controls was incorrectly trusted. The original balanced comparator recovered 98/192, but it pooled the measurements while the adaptive learner filtered them. The follow-up used new seeds to isolate allocation from filtering.

| Fresh systems | Adaptive filtered | Uniform filtered | Adaptive pooled | Uniform pooled |
|---|---:|---:|---:|---:|
| Three factors, 64 | 60 | 58 | 60 | 43 |
| Offset sensors, 64 | 59 | 63 | 59 | 54 |
| Six factors, 64 | 58 | 29 | 58 | 1 |
| **Informative, 192** | **177** | **150** | **177** | **98** |
| No useful mode, 64 | 0 | 0 | 0 | 0 |

Uniform selection sees 30 observations per mode and can filter to the best mode. All methods use 120 observations to calibrate the sensor map. Adaptive filtering gained 14.1 percentage points over uniform filtering (paired 95% case bootstrap interval +7.3 to +20.8). Six-factor systems account for the advantage. The effective number of independent factors, smoothness of the sensors and presence of isolated interventions are strong assumptions. Arbitrary hidden causes cannot be identified this way.

## 4. Does the complete loop improve predictions?

[Joint protocol](joint/protocol.json) · [Locked predictions](joint/lock.json) · [Scores](joint/scores.json) · [Owner](../../discovery/end_dimension.py)

The integrated replication used the same software functions and dynamics datasets with fresh layouts, offsets, seeds and observation draws. This is a stress replication after development on those domains. It is not a new independent domain. The software functions have 200 reserved queries each. The dynamics datasets use 100. The first 60 labels fit initial proposals. The remaining 20 assess them. The selected family is refitted with the 80 available labels, including an internal holdout for symbolic ranking.

| Software prediction | Error ≤ 0.1 out of 103 | Median error |
|---|---:|---:|
| Learned coordinates with expression | 23 | 0.2425 |
| Expression with residual correction | 48 | 0.1321 |
| Kernel on learned coordinates | 53 | 0.0873 |
| Raw kernel | 60 | 0.0693 |
| Even allocation and validation choice | 60 | 0.0606 |
| Full system | 64 | 0.0638 |

Paired 95% bootstrap intervals on mean log₁₀ error ratios were −0.133 to +0.029 versus the raw kernel and −0.073 to +0.059 versus the balanced portfolio. Both include zero. Median error on the 14 dynamics datasets was 1.016 versus 0.925 for the raw kernel. Both solved 2/14 at the chosen 0.1 threshold. The raw predictor needs no calibration pairs and is cheaper. The balanced portfolio has the same observation budget as the full system, with validation choice and no evidence veto.

The code selected raw inputs 41 times, mapped kernels 30 times, residual correction 25 times and plain expressions seven times on software functions. Median fit and selection took 516 ms, with 0.423 ms to replay a batch of 200 queries after loading JSON. Median saved predictor size was 9,164 bytes. The kernel versions can cost more storage than the 80 labeled rows alone. All 117 software and dynamics predictors replayed their locked outputs after serialization. Timings are local CPU measurements under five-worker load, with single-thread numerical libraries.

## Verification and boundaries

Every trial stores a protocol, a prediction hash and a separate score ledger. The owner knows the source and grades after prediction. Learner modules receive numerical arrays and constrained callbacks. These are local code boundaries, without adversarial isolation. Training on public physics observations, development on earlier results, related tasks and shared benchmark owners limit independence. The bootstrap calculations resample datasets or cases and do not adjust for multiple comparisons or related equations. Numerical accuracy does not establish mathematical equivalence or causal understanding.

Extract the [CPU demo](dimension-demo.zip) into an empty directory. Tested with Python 3.12.10, NumPy 2.5.5, SciPy 1.18.1 and scikit-learn 1.9.1. No evaluation data is bundled.

~~~text
python -B -m discovery.dimension_demo --seed 0 --save predictor.json
python -B -m discovery.dimension_demo --seed 0 --dense
python -B -m unittest discovery.test_dimensions
~~~

The first run demonstrates how to save a fitted predictor. The second removes the useful experiment. Neither is benchmark evidence. From the full Forma checkout, the saved ledgers can be checked with these commands.

~~~text
python -B -m discovery.dimension_trial grade
python -B -m discovery.coordinate_trial grade
python -B -m discovery.manifold_trial grade
python -B -m discovery.coordinate_stress grade
python -B -m discovery.inquiry_trial grade
python -B -m discovery.allocation_trial grade
python -B -m discovery.end_dimension grade
python -B -m unittest discovery.test_dimensions discovery.test_possible
~~~

**Next decision** — Before expanding the architecture, evaluate whether learned coordinates change a software decision. Give Forma only real project traces, a bounded sandbox and an unfamiliar issue. Require it to propose the probes, produce a failing behavior and preserve independent controls at equal cost against a raw-trace baseline. The [existing historical study](../field/README.md) still has zero independently verified repairs across 181 reports. No historical repair score was claimed or rerun here.
