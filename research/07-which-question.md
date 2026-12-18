# Which question should Forma ask next?

12 December 2026 · [Plan](probe-plan.md) · [Python](probe.py) · [Initial results](probe-results.txt) · [Repeat with diagnostics](probe-diagnostic.txt) · [Implications for the foundation](06-foundation.md)

**One useful question can look like general intelligence.** In this result a simple history-based rule chose the empty string first for every pair. That one question revealed a difference in 406 pairs. There was no evidence of individual judgement in its first choice.

## Method

The [earlier analysis](05-measurements.md) identified 805 cross-package function pairs in 126 groups that matched on 480 encoded results. We already knew one empty-input example. Of these pairs, 790 disagree somewhere on the other 2,006 stored inputs. No difference was recorded for the remaining 15. We did not run new package code.

For each pair count how many other pairs each input separated. Rank by descending count, ties in stored order. Exclude both packages. In the strict version also exclude every pair that had the same initial 480-result history. Depending on the pair, 264 to 804 training pairs remain, median 318. The test pair's later outcomes are used only for scoring. We selected neither the functions nor the menu in this experiment.

For a pair separated by d of N available inputs, the chance of at least one difference in k uniform draws without replacement is 1 − choose(N−d,k) / choose(N,k). Summing those probabilities gives expected counts. These fractional counts are not observed trials.

## Results

| Method | 1 input | 8 inputs | 32 inputs | Average across groups at 8 |
|---|---:|---:|---:|---:|
| Uniform, expected | 7.7 | 56.4 | 176.8 | 7.63% |
| Existing order | 0 | 431 | 460 | 55.50% |
| Frequency excluding packages | 406 | 434 | 511 | 57.88% |
| Frequency excluding packages and history | 406 | 436 | 480 | 57.88% |

For the planned eight-input comparison the strict rule distinguished 436 of 805 pairs, against 431 in stored order. The difference is five pairs overall, or 0.62 percentage points. At 32 inputs its equally weighted group average was 63.80%, below the existing order's 65.52%. Groups and pairs overlap through shared functions. We make no claim of statistical superiority.

## After looking at results

The diagnostic rerun reproduced all initial aggregate results. The strict rule ranked position 2 in the remaining inputs first for all 805 cases. That is zero-based column 482 overall. The archived input list identifies it as the empty string. The stored order already encounters it on the third probe. That explains why the large first-step advantage mostly disappears at eight. The diagnostic does not establish which individual cases account for the five-pair net gap.

The method is a human-written ranking over prepared inputs. It does not learn to generate an experiment. It does not inspect downstream callers, infer intent or prove equivalence. There may be shared code across packages. The corpus is limited to this selection of functions and encoded string-input traces. This is retrospective evidence about test selection, not a held-out evaluation of a deployed system.

## Next comparison

Use a previously unseen set of real call sites. Freeze the available observations, actions, time budget and scoring before inspecting answers. Include a strong fixed order that tries the empty string early. Compare to a chooser allowed to inspect the caller. Shuffle the caller context as a control. Score whether the selected test changes the right downstream decision. Record failures, unanswered cases, cost and accidental changes. A different question on every case is not itself a win. Sometimes one question really is best.

To reproduce, run `python Forma-research/probe.py` from the workspace. The input check reads literal strings at a dataset-specific offset using pickletools. The script does not execute the archived pickle.
