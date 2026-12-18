# A verified source mismatch changed the readability result

14 December 2026 · [Protocol](protocol.md) · [Frozen predictions](forecast.json) · [First score](results.json) · [Audit](audit.json) · [Storage precision](rounding.json)

**The same code forecasts scored 50.01% against the later archive and 70.97% against realigned survey means on 345 uniquely linked records.** Nothing in the model changed. The original evaluation on all 356 records was 50.12%. Both results remain visible. The second is a diagnosis after observing a failure. It is not a new independent pass.

## What was attached to each snippet?

[CoReEval](https://github.com/Cwendkuuni/CoReEval) provides code and reported human readability means. Study-specific Java examples from Scalabrino and Buse were used for training and development. On 4,833 comparisons in development the main model scored 77.07%. The near-random result on the three-language Dorn portion prompted an identity check. The first stored rating was 3.6666667461 in all three languages.

1. Obtained the [earlier study's raw Dorn archive and accompanying ARFF table](https://dibt-research.unimol.it/report/readability/). Matched snippets by the normalized token sequence alone. Of 356 later records, 345 had one match, nine had more than one and two had no match. The last eleven were only excluded in this separate audit.
2. The earlier archive has 360 snippets and 76,741 valid ratings after the first column. Every language has one more column than files. Its first column contains 5,468 distinct integer identifiers in exactly the same order across languages. Only three of those identifiers are in the rating range. Treating them as ratings gives 3.6666666667.
3. For **all 345** unique matches, the later minimum, maximum and single-precision mean agree with the column **one position before** the corresponding rating column. None of the 345 means match the corresponding position at that precision. The first strict double-precision test captured only 24 matches within 0.00000001. The [precision audit](rounding.py) checked every residual, the stored binary32 representation and half a binary32 spacing plus decimal rounding. The largest preceding-column error was below 0.000000237. The smallest corresponding-column difference exceeded 0.00129.
4. An independent check used only line counts to align the three language blocks to the earlier ARFF table. Raw line counts matched 324 of 360 entries. Ignoring trailing line breaks matched 359, against at most 175 in any other language-block order. Only after choosing that order did we compare to its separate readability classes. Across 32,231 opposite-class comparisons, the corrected means favor the readable class 99.75% of the time versus 58.17% for the shifted values, with half credit on ties. The classes may derive from the same raw votes. This is corroboration of the join, not another independent vote.

The data support a one-column shift in this copy of these particular records. The precise upstream processing step is unknown. This finding says nothing about unrelated releases or the other labels in the collection. [Pinned sources](source.json) · [Audit procedure](reconcile.py). Raw code was measured statically. No source snippets were executed or redistributed.

## What was learned?

The model combines five tree regressors and a regularized kernel over relative formatting, operators, names and scale. Inputs have no source ID, language or file identity. Every pair with unequal recorded means within the same language and kind of code counts, giving the four settings equal weight. These are orderings of aggregate readability ratings, not direct votes on which implementation to ship.

| Comparable setting | Linked snippets | As supplied | Realigned | Realigned, at least one rating point apart |
|---|---:|---:|---:|---:|
| CUDA production | 113 | 47.43% | 70.92% | 86.08% of 1,688 |
| Java production | 90 | 49.09% | 67.88% | 78.48% of 446 |
| Java tests | 31 | 56.77% | 75.91% | 100% of 30 |
| Python production | 111 | 46.76% | 69.15% | 94.81% of 559 |

The realigned 95% resampling interval by related-snippet group was 67.38–74.12%. Character count alone gave 63.29%. The gain was **7.68 points**, interval +1.83 to +9.11 against the strongest predeclared simple measure. It missed the ten-point requirement. The tree alone gave 71.27% and omitting the explicit size block gave 71.22%. No need for the more complicated blend has been demonstrated. A useful readability signal is plausible. This cannot identify an individual's taste or say whether the code is correct.

## Architecture consequence

A hash can prove the system read the same mistaken association twice. The learner needs a separate record of who was measured, what was rated, which index established that link, the numeric precision, who supplied the judgment and how that link was checked. On a contested join, preserve the original forecast, quarantine the label, test against independent evidence and replay model selection only with a fresh blind evaluation. Do not repair a disputed label by choosing the one a model prefers.

Use the existing pinned raw copies with evaluate.py grade, reconcile.py and rounding.py. Rebuilding in a clean folder starts with the parent releases.py readability command, then corpus.py, evaluate.py dev, evaluate.py freeze and evaluate.py predict. The [reconciliation plan](reconciliation.md) was written after the first score. Source code is not licensed here for downstream use. The audit makes no new test reservation.
