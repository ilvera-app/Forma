# Can remembering a designer help on a new brief?

14 December 2026 · [Protocol](protocol.md) · [Frozen choices](decision.md) · [Predictions](forecast.json) · [All results](results.json) · [Previous anonymous experiment](../taste/README.md)

**No reliable personal advantage in this trial.** On 15 unseen groups of briefs the personal forecast got 512 of 900 strict preference comparisons right, **56.89%**. The 95% resampling interval by whole group is 52.89–60.89%. Popularity based on the source system scored 56.06% and conventional appearance 45.78%. The advantage over the stronger control was 0.83 points, with an interval of −5.61 to +7.28 points. The declared targets were 70% agreement and a 10-point advantage. Both failed.

| Forecast | Agreement |
|---|---:|
| Remembered individual adjustment to the common factor | 56.89% |
| Same model, personal history exchanged with another designer | 54.22% |
| Same model, no personal term | 54.33% |
| Anonymous preference alone | 55.89% |
| Independent tree learner | 57.89% |
| Personal history of past source rankings | 54.83% |
| Measurements with the main source differences removed | 50.78% |
| Image format, dimensions, opacity and size alone | 54.89% |
| Randomized training ranks | 51.78% |

The personal adjustment helped five of ten reviewers against both the corresponding anonymous and exchanged-history variants. Its gain against the strongest predeclared personal control has a 95% interval of −2.67 to +3.56 points. This fails the majority and uncertainty requirements. Among the 279 comparisons where the primary and popularity forecasts directly disagreed, 142 went to the primary method. The split between aesthetics guidance (52.22%) and detailed description guidance (61.56%) could reflect the prompts, the two distinct panels of reviewers or both. The data cannot isolate that difference.

## Two reasons to be careful

- A separate model inferred which of the four systems produced **89 of 120** held-out designs from appearance alone. The ability to identify a source makes a shortcut possible even when the main learner never sees its name. Projecting away directions that separate the training sources reduced the anonymous kernel's 55.89% to 50.78%. This can remove both fingerprints and genuine quality signals. We cannot identify how much of each was lost.
- The 900 comparisons involve 180 distinct design pairs seen by five judges each, and 133 pairs had votes both ways. Even an oracle allowed to read the votes and set an independent majority decision on every pair could only get 77.78% over these observations as a single anonymous judge. A known individual's record contains different information. Reversing the supplied alternatives on all 675 held-out four-way presentations across all axes gave zero discrepancies above tolerance.

The additional dimensions are separate targets. On color fidelity the main predictor reached 61.56%, visual hierarchy 55.33%, mood 54.22%, color harmony 60.44%, spatial accuracy 61.11% and typography 60.67%. The independent assessment remains inconclusive. Keep measured visual properties and individual feedback in memory with the actual brief. Do not assign autonomous design authority or promote an average style to a person's rule.

## Provenance and reproduction

[Zhu et al., TASTE](https://huggingface.co/datasets/purvanshi/TASTE), published designer rankings under the MIT license, © 2026 Lica. [Pinned revision and checks](source.json). The scorer, grouping and feature extraction here are local. No code from the dataset was executed. Two prompts involved ambiguous eight-way associations. The predefined four-item requirement excluded ten such sessions before fitting. [All counts](partition.json) and [sensor details](estimators.md). The screen measurements took about 454 seconds locally. Cases include repeated alternatives, judgments and related variants grouped by user intent. Resampling estimates uncertainty on new briefs for this reviewer pool. The sample does not certify performance on a new pool.

Use read_release.py tables, read_release.py images, grouping.py group partition, features.py, assessment.py dev, assessment.py freeze, assessment.py predict and assessment.py grade in a clean local copy. Running the final grading command on this copy rechecks all locks and the saved estimates. Do not treat this sample as a new independent test again. No votes, raw images or evaluator records are exported into the public report. These graphic decisions do not replace the required user judgments about software design under [Chapter 4 D](../../intent/contract.md).
