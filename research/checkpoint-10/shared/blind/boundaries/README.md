# When do two experiences belong together?

[Follow-up · Learning which evidence to inspect](attention/README.md) tests a student that orders reads while an independent check keeps all possible source assignments open.

12 December 2026 · [Checkpoint 10](../../../README.md) · [Earlier memory experiment](../README.md)

**Recommendation.** Keep the original links between calls and their sources. Let a learned model suggest several possible groupings. Ask whether the pending decision actually depends on a disputed link. When correctness matters, use independently established constraints or read the original evidence. A grouping can fit the observations while ruling out the real history.

## Finding boundaries without labels

[Plan](plan.md) · [Training](train.py) · [Model hashes](train.txt) · [Evaluation](test.py) · [Output](results.txt)

We reused the controlled Python argument binding task. Each symbol records eight edits on one generated call. We shuffled the order of signature shapes and took 8 to 64 calls from each. The model saw 96,246 consecutive symbols without names, lengths, source IDs or markers. We supplied a hidden Markov model, its state count and a bias toward continuity. Each step can keep its state or draw a fresh state, potentially the same one. Several states can produce the same symbol. The program learned emissions, state frequencies and a restart rate of about 3.17% per call. A restart is a hypothesis about changing context.

On 34,163 evaluation calls from 938 shapes, the model marked 615 boundaries. Of those, 549 landed exactly on a real change, giving 89.3% precision and 58.6% recall. The Bayesian detector found 541 in 701 guesses. A quarter of the training stream also yielded 549 hits. The full model improved prediction slightly. Exact location remains uncertain, especially when adjacent sources behave alike. Shuffling evaluation order reduced average precision from .763 to .028, near the .027 frequency of boundaries.

Next-call prediction uses past calls only. Boundary estimation also uses later evidence. Lower bits per call means better prediction.

| Workload | Learned 32 states | Bayesian detector | True starts with learned emissions |
|---|---:|---:|---:|
| Original | 2.579 | 2.934 | 2.458 |
| Changed call habits | 2.666 | 2.553 | 2.557 |
| 600 fresh generated shapes | 2.785 | 2.722 | 2.676 |

The primary difference was −0.355 bits, with a 95% resampling range of −0.370 to −0.341 using 50 contiguous blocks. Both changed workloads reversed the ranking. The detector uses a Dirichlet prior of total weight one, restart probability .05 and run cap 256. The Markov baseline's boundary score is a heuristic likelihood ratio. The training and test shapes are disjoint, but these tests use the same generator and earlier evaluation material.

## Changing which memory to trust

[Sequential mixture](switch.py) · [Output](switch.txt). Exploratory after the reversal. We replayed original, changed, scrambled, 450 new long signatures and original again without telling the predictor when conditions changed. The mixture tracks the learned model, Bayesian detector and overall frequencies. It updates weights from each outcome after predicting it. A small fixed probability .001 redistributes weight so a previously weak predictor can recover.

On changed calls the combined prediction used 2.509 bits, beating each individual predictor. On new long signatures it used 2.522 versus 2.572 for the best individual. Across the stream it used 2.926 versus 3.181 for the best fixed predictor. The switching component gave the learned model 96% average weight when the original workload returned. We did not measure execution speed. This runs all three predictors.

Half the initial probability goes to a fixed Bayesian mixture and half to the switching strategy. Consequently every sequence gets at least one sixth of the probability of any fixed component. In exact arithmetic cumulative log loss is at most log₂(6) bits above the best of these three fixed predictors. This bound covers prediction loss only. The code checks every prefix and computes fixed weights in log space to avoid losing a predictor through numerical underflow.

## When order is unavailable

[Alternative splits](overlap.py) · [Examples](overlap.txt). This separate test uses the previous 14 families learned from **grouped** development histories. The unlabeled sequence model did not learn these rules. We supplied two sources of 32 calls each and hid which call came from which source. All 938 actual splits satisfy the family constraints in this sample.

Of the 683 mixtures that failed the earlier single-family encoder, 470 had a unique unordered pair of histograms and 213 had several. All 255 that fit one family also admitted several splits. Uniqueness concerns counts, never individual call identities. To test it, enumerate family pairs, satisfy the count constraints and check alternative unit transfers. Feasible integer allocations in one box with fixed sum are connected by such transfers. We verify unique answers against hidden counts.

In case 10, renaming an argument affected at most 21 of 32 calls in the worse source. Another split of exactly the same observations allowed 32 of 32. Choosing a single plausible grouping can change an engineering decision.

## Read only what changes the decision

[Queries](zoom.py) · [With learned families](zoom.txt) · [Without](unrestricted.txt). This exploratory test asks whether each edit changes or rejects at most a given number of calls in each source. We compute the range over all permitted splits. If they disagree, retrieve the source labels of all calls with one selected pattern. Repeat until every remaining split agrees. Pattern selection uses uncertainty, cost and number of relevant edits. It is a heuristic. We checked all 7,504 answers at each threshold against the original histories.

| Maximum affected per source | Already resolved without reads, out of 938 histories | Source labels read using families | Without families |
|---|---:|---:|---:|
| 8 | 798 | 1,755 | 5,447 |
| 16 | 590 | 9,960 | 24,734 |
| 24 | 548 | 13,861 | 33,391 |

There are 60,032 available source labels. Reading the mixed outcomes, indexing them and doing the inference also have costs. Neither method minimizes reads by proof. Run zoom.py with --unrestricted for the comparison.

## The failure that matters most

[Scope audit](scope.py) · [Output](scope.txt). We mixed the two earlier stress streams separately. In the first 1,500 pairs, the original family rules excluded the true allocation 90 times. They flagged 35 as impossible. In 42 cases they still admitted an explanation yet silently excluded the true worst count on at least one edit. The remaining 13 retained the true counts within the bounds. Case 72 gave a range of 19–28 when the real count was 32. The second stream also had 42 silent failures. The previous 15-family revision cleared both streams, with the first stream used to learn the revision.

**Next experiment.** Let the learned views choose which evidence to inspect first. Keep an unrestricted check for decisions requiring certainty. Measure the extra source reads needed to match full replay on unseen edits and new projects. Require direct comparisons with unrestricted querying and complete replay, including time and storage. This leaves concept formation, taste, intent and project-scale engineering open.

Run the scripts from this directory using the parent experiment's Windows environment plus scikit-learn and threadpoolctl. The saved model supports test.py and switch.py without retraining. The overlap, zoom and scope scripts read earlier saved arrays and dictionaries. Training regenerates model.npz.
