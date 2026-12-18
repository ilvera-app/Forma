# What fifty perspectives changed

[Question and plan](perspectives.md) · [Earlier ratings](taste-results.md) · [Choosing a question](questions_for_people.md) · [Architecture](taste-architecture.md)

**Averaging 50 separate critics lost to a single population estimate.** Learning which differences matter to this person helped. On websites it was worth retaining 50 for research. The improvement over 12 was small. On code the comparison with 12 was inconclusive.

A person who usually likes spacious, restrained layouts may want a loud, playful launch. Replacing that person's history with someone else's damaged the rankings. We have yet to demonstrate how reliably Forma recognizes a deliberate exception within the same person's work. Context must remain separate from identity.

## Matched trials

Each cell is agreement on pairs of items that the same person rated differently. A forecast tie gets half credit. There are 291,087 website pairs from 3,684 people and 15,139 within-language code pairs from 922 people. Training excludes the test people. Access to their earlier ratings is confined to the other half of the items. Both directions are evaluated. See [website scores](panel-results-sites.json) and [code scores](panel-results-code.json).

| Method | Websites | Code readability |
|---|---:|---:|
| One population estimate | 69.11% | 67.81% |
| Fifty estimates trained on disjoint random groups, equal vote | 68.32% | 67.71% |
| Fifty learned perspectives, equal vote | 68.97% | 67.51% |
| Earlier personal correction | 71.31% | 68.37% |
| Five learned perspectives after feedback | 71.26% | 68.25% |
| Twelve after feedback | 71.50% | 68.51% |
| **Fifty after feedback** | **71.67%** | **68.66%** |
| Fifty after another person's feedback | 65.16% | 67.03% |

The paired gains over one population estimate were **2.56 percentage points** on websites (95% interval 2.26 to 2.87) and **0.85** on code (0.18 to 1.54). The gains over twelve were **0.17** (0.03 to 0.31) and **0.15** (−0.35 to 0.63). Over the earlier personal correction the gains were 0.37 (0.17 to 0.56) and 0.29 (−0.16 to 0.75). Resampling by person keeps their pairs together. These intervals are conditional on these items and models. The same source studies were used in earlier development. The evidence falls short of a ten-point gain.

The disjoint groups shared the same sensors. Their predicted page scores had a mean pairwise correlation of .96–.97, and the code scores .87. The learned preferences had .25–.27 and .30–.35 respectively. Even then the effective dimension of the differences was roughly 4–5 for websites and 7–8 for code. This is a spectrum estimate. It is not a count of personalities. [Website diagnostics](panels-sites.json) · [Code diagnostics](panels-code.json) · [Solver and direct numerical check](perspectives.py)

## Could a better question help?

For each person, replay a recorded comparison between two earlier items. The answer can be either item or a tie. Neither item can participate again. Keep the target ratings hidden. Choose questions with the greatest expected impact on today's decisions, the greatest disagreement between views, maximum uncertainty about the reply, or a seeded random policy. The budget permits up to four comparisons, including fewer for short histories. These are counterfactual replays of ratings. We did not have conversations with these people.

| Comparison policy | Website after one | Website after four | Code after one | Code after four |
|---|---:|---:|---:|---:|
| No question | 69.05% | 69.05% | 67.84% | 67.84% |
| Random | 69.53% | 70.15% | 68.18% | 67.82% |
| Uncertain reply | 69.20% | 69.78% | 67.69% | 67.57% |
| Disagreement | 69.86% | 70.44% | 67.98% | 67.94% |
| **Expected impact** | **70.14%** | **70.56%** | **67.87%** | **68.01%** |

One targeted website comparison came close to the observed accuracy of four random comparisons. This was an exploratory observation. Equivalence and real time savings were not established. Against random at equal budget, the gain after one was 0.61 points (0.37 to 0.85), and after four it was 0.41 (0.19 to 0.63). The code gain after four was 0.19 (−0.39 to 0.75). A different feedback channel was calibrated from training material for these replays. Its initial score can differ slightly from the full-history estimator.

If every possible final answer leaves every outstanding decision unchanged we can omit the question. Exact replay saved 74 of 28,326 website comparisons and 421 of 5,169 code comparisons. Many individual decisions had become stable (307,705 of 358,698 and 17,814 of 20,739). One changed decision can still require the question. Neither domain cleared the 10% stopping threshold. Stability across replies does not prove a good choice.

[Question simulator and exact check](questions_for_people.py) · [Separate grader](elicitation_score.py) · [Website results](active-scores-sites.json) · [Code results](active-scores-code.json)

## Scope of the finding

This implements a learned starting distribution and online revision of influence. Each view has a prediction, its contribution to disagreement, and the change in its weight on receiving news. The views share a representation and training data. They are correlated statistical models. The experiment has no enduring, self-modifying personalities, subjective feelings, independent will or demonstrated original creation. The next test must separate quality, suitability, surprise and preference on the same work.
