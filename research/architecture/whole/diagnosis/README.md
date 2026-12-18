# Which test should run next, and where else will the fault appear?

14 December 2026 · [Protocol](protocol.md) · [Mathematics](algebra.md) · [Locked evaluation](final.md) · [Results and intervals](results.json)

**Reject the extra learned sensitivity adjustment. Keep conditioning on actual replies, and preserve a possibility outside the known causes.** The simpler learned variant was best on both tasks. It estimated the prior probability of different effects and a background failure risk while keeping their three strengths fixed. The proposed full model also learned how each test responds when an effect reaches it. That extra freedom reduced the second score in all three projects. These are simultaneous comparisons. The winner needs a new, independent test before promotion.

## Historical faults

Use [Donghwan Shin’s MIT-licensed archive](https://github.com/donghwan-shin/Diversity-aware-Mutation-Testing/tree/f8d8376e0efe345161f26ff6483a404c8548fe1c) from the work on [diversity-aware mutation testing](https://doi.org/10.1109/TSE.2017.2732347). The source contains test reactions to artificial modifications and a separate real-fault bit. No Java code was run. Chart and Lang supplied 90 development versions. The remaining 263 versions have 836,392 test entries, 243,415 artificial interventions and 1,117 recorded positive observations on real faults. The learner saw permuted, anonymous matrices of artificial outcomes. The assembly of this pool can depend on the location of the historical defect. These observations cannot establish pre-build performance or eliminate the cost of constructing the matrix.

The first decision used the mean hit rate at budgets of 1, 2, 4, 8, 16 and 32. The second used average precision for finding all remaining failures **after every strategy received the same eight observations** chosen by additional coverage. The 47 versions with no remaining failures contribute zero to every second score. A different sequence of eight answers would be a different task.

| Method | Hit score | Found by first test | Found by 8 | Found by 32 | Remaining average precision |
|---|---:|---:|---:|---:|---:|
| Expected random | 2.48% | 0.8 | 5.6 | 18.0 | 0.58% |
| Greedy additional coverage | 36.95% | 19 | 111 | 197 | — |
| Pair distinction | 38.66% | 20 | 117 | 201 | — |
| Soft disagreement with answers | — | — | — | — | 20.36% |
| Fixed latent model | 36.82% | 20 | 109 | 197 | 18.72% |
| Learned prior and background only | **41.51%** | **30** | **127** | **204** | **22.13%** |
| Full model | 41.06% | 29 | 121 | 201 | 20.82% |

For example, on Closure-102 the full model reached a failure at test ten, the smaller model at thirteen and additional coverage at twenty. On Closure-100 additional coverage reached the first failure immediately and both learned versions used two tests. The full model's eight-test sequence and the common evidence sequence need not find the same failures.

| Held project | First, full | First, smaller | Second, full | Second, smaller |
|---|---:|---:|---:|---:|
| Closure | 39.10% | 40.23% | 22.05% | 22.98% |
| Math | 47.57% | 47.25% | 21.37% | 22.75% |
| Time | 25.93% | 25.93% | 12.72% | 15.62% |

Paired 95% resampling by project gave −1.13 to +0.32 points for the full model's first score against the simpler model, and −2.90 to −0.93 for the second score. There are only three project clusters. By version the intervals were −1.39 to +0.44 and −2.58 to −0.11. The full model's second score without using the observed answers was 12.52%, down 8.30 points. Updating beliefs from observations was helpful. Overall dominance failed.

## The essential limit

The archive had 70,974 distinct nonempty patterns across the held tables. Only **111 of 263 real fault vectors** were identical to a recorded artificial pattern or the empty pattern. On 8,491 controlled hidden states drawn from the catalog the learned schedule entailed 22,295,173 remaining results with zero errors. Permitting one arbitrarily located bad reply reduced this to 20,756,702 with zero errors. Adaptive separation learned 26,198,107 with zero errors using fewer inspections. These are related test cells on deliberately known states.

On the real faults, assuming this same catalog was complete would have incorrectly settled 400 results across 98 versions. In 42 versions a single candidate remained after eight shared observations. **Nineteen of those singletons were still wrong on one or more unseen tests.** The active [evidence rule](../witnesses.py) withholds all unobserved commitments when the outside world is unrestricted. It still allows forecasting which test to run. This resolves the overclaim without pretending that withholding is useful recovery.

## Checks and costs

- [Independent probability checks](checks.json) covered 8,076 complete worlds, 3,240 parameter derivatives and 2,455 candidate subsets. A zero-active-column case exposed an empty-array error in the first implementation. It now takes the explicit outside state. [Ranking check](scoring-check.json) tested 11,948 orders and a concrete greedy selection attaining 95.63% of the optimum. [Logical replay](limits-check.json) tested 42,129 observations and budgets plus an out-of-catalog counterexample.
- [Fit and locks](decision-lock.json) separate parameter selection from [first choices](initial-forecasts.json), [conditional forecasts](conditional-forecasts.json) and final answers. The main fit took 17.97 CPU seconds. Making all schedules together took 89.81 seconds across 263 versions. Conditional prediction across all competitors took 17.31 seconds. The recorded peak was 581.58 MiB including the controls. This is a research batch, outside the compact live decision budget.
- To verify from this folder, run python -B sealed_effects.py verify judge. To rebuild use the [catalog](catalog.py), [compressed retrieval](retrieve.py), [custodian](isolate.py), [development](development.py) and [staged evaluator](sealed_effects.py). Store raw measurements privately. A repeat on these exposed projects cannot be called a new qualification.
