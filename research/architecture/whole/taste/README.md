# Design quality on unseen Android applications

14 December 2026 · [Protocol](protocol.md) · [Data census](population.json) · [Prediction lock](forecast.json) · [Grades](results.json) · [Individual-rating bound](reliability-test.json)

**Reject the appearance model as a judge of taste.** The primary forecast gives the right ordering on 9,332 of 16,789 non-tied cross-application mean design ratings. That is 55.58% against a 70% target. The central 95% resampling interval by family is 49.74–61.34%. Population-winner proximity gets 53.48% and typical appearance 52.68%. The 2.10 point advantage over the stronger control has an interval of −4.82 to +8.72 points. The combined model also failed to demonstrate an advantage over the other measurement controls. It narrowly trails the pooled tree alone at 55.64%. No improvement claim survives these comparisons.

| Forecast | Pair order | Mean absolute error per app | Pair order at gaps of at least two points |
|---|---:|---:|---:|
| Design, 10-point scale | 55.58% | 0.463 | 65.13% |
| Aesthetics, 10-point scale | 54.68% | 0.535 | 65.64% |
| Usability, 10-point scale | 56.10% | 0.500 | 65.34% |
| Learnability, 5-point scale | 62.37% | 0.261 | — |
| Efficiency, 5-point scale | 61.73% | 0.286 | — |

Different outcomes require different supervision. Aesthetics and usability favored opposite screens in 1,657 eligible pairs. The model predicted a split on only 184 of them and got both directions right on 101. Its apparent agreement on the common cases hides a failure to recognize tradeoffs. The remaining appearance features can be retained as measurements.

## Feedback and dissent

Reading a first human critique changed the forecast for the **remaining** ratings from 53.61% to 53.24%. A first rating alone gave 48.26% with ties worth half credit. Two of 201 first comments could not be safely attributed and used the original forecast. No evidence of useful transfer from this kind of anonymous feedback. A new review should attach to the issue and the decision that it actually addresses. It should not overwrite a personal preference, another person's rating or a different design axis.

The other diagnostic uses all cross-products of ratings on the 201 evaluation screens, from 174 apps and 170 related groups. Among 19,856 cross-app screen pairs with a strict comparison, **14,296 have votes in both directions**. Even an oracle allowed to read the votes and choose a different majority for every pair can match at most 75.01% of the 127,390 strict comparisons. The learned score gets 53.73%. [Derivation and scope](reliability.md). The oracle bound says nothing about the possible agreement with a known person. There is no information identifying a single person's consistent choices in this experiment.

## Reproduction and limits

[Google Research UICrit](https://github.com/google-research-datasets/uicrit) ratings, licensed CC BY 4.0, were joined to [Rico](https://www.interactionmining.org/archive/rico) using [screen images](https://huggingface.co/datasets/Voxel51/rico) and [package IDs](https://huggingface.co/datasets/creative-graphic-design/Rico). [Pinned sources](sources.json). Local research only. Derived measurements include image statistics, geometric layout, spatial and technical controls, a learned regression and ordering of mean scores. No screenshots, reviews or weights are distributed here.

There were 2,981 ratings on 1,000 screens. Group assignment used application and visual identity, including 103 close pairs and a repeated image. Fit used 606 screens, development 193, final evaluation 201. Each evaluation item had at least two annotations. A single missing learnability cell in the source was omitted from means. Only comments with human provenance and aligned source arrays were considered. The original source includes labels. Separation and a local lock prevent their use by the forecasting code. They do not prove external blinding.

Recreate inputs using [acquisition](acquire.py) and [measurement](screen.py). In a clean copy run opinions.py dev, reliability.py dev, opinions.py freeze, opinions.py predict, opinions.py grade and reliability.py test with local Python. The forecasting path persists the unassisted branch before opening the assisted source. Retain the first [code and data lock](lock.json). On this copy the two grading commands recheck it and the saved estimates. Do not tune against this panel. The separate [Chapter 4 D gate](../../intent/contract.md) still requires human judgments on common briefs and unseen projects in both code and visuals.
