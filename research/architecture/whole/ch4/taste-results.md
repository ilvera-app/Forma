# Can Forma learn when a particular person will disagree?

14 December 2026 · [Original chapter criteria](../../intent/contract.md) · [Earlier designer result](../preference/README.md)

**Yes, in two limited tests.** On ratings of unfamiliar websites, using the right person's history yielded 6,399 additional correct comparisons out of 291,087 over the shared predictor. On code the effect was smaller. On the separate Calista study using direct votes, the evidence for personalization was inconclusive. Keep a personal component in the architecture and keep the gate open.

| Independently held people and items | People or sessions | Derived or direct choices | Shared | Exchanged history | Own history | Own minus shared, 95% by person |
|---|---:|---:|---:|---:|---:|---:|
| [Website ratings](response-results.json) | 3,684 | 291,087 derived | 69.11% | 67.53% | **71.31%** | +2.20 points [1.98, 2.41] |
| [Readability ratings](code-people-results.json) | 922 | 15,139 derived | 67.81% | 67.57% | **68.37%** | +0.56 [0.05, 1.09] |
| [Calista votes](pages-results.json) | 174 sessions | 2,528 direct | 64.08% | 64.44% | **64.64%** | +0.55 [0.00, 1.11] |

These are separate studies. Their numbers cannot be combined. Shared represents a learned population comparator available for new items. A popularity lookup for a page with no votes ties. Using that tie as the strongest baseline would exaggerate the gain. Calibration of the personal component used people disjoint from both the population and final test groups in the first two rows. Samples within the same person are correlated. The uncertainty calculation carries a whole person's observations in each draw. It is conditional on the fitted models and image set. Individuals are identified only by their published study keys.

## What made a difference

The [personal aesthetic study](https://openaccess.thecvf.com/content_ICCV_2017/papers/Ren_Personalized_Image_Aesthetics_ICCV_2017_paper.pdf) and [DesignPref](https://arxiv.org/abs/2511.20513) point to the need to model departures from shared quality. Simply remembering what someone last liked can mistake an attractive design for a preference for its style. We estimate the difference between what usually appeals to people and how this person rated examples with similar properties. The sensitivity of each measurement to earlier feedback is learned from separate people.

On the website study the two predictors disagreed on 29,363 pairs, about one in ten. The personal direction was right 60.90% of the time on those disagreements. It was still wrong on about four in ten. Treat departures as recommendations with reasons and uncertainty. One reviewer's choice cannot become everyone's rule.

- [Removing evidence](taste-audit.json) reduced personal accuracy from 71.31% with available history to 71.07% with at most eight previously rated pages, 70.28% with four, 69.54% with two and 69.11% with one or zero. Each support page here averages the two ratings from that person. The curve is a diagnostic on the same people. A single centered observation carries no relative information.
- When other people had rated the *same* items, website agreement reached 76.07% compared with 74.08% for the shared predictor. Code reached 74.71% compared with 74.24%. These are easier conditions. The model still received zero ratings from the evaluation person on the query items.
- The [code test](code_people.md) applies the same learning rule with code features and separately fitted weights. Among novel snippets agreement was 74.23% on CUDA, 66.26% on Java and 63.35% on Python. The transfer is of the method. It does not show that learning someone's taste in pictures predicts what code they like.
- On the [direct-choice study](pages.md), the first valid presentation rule, retaining no duplicate answer, reconstructed the 5,094 published preferences with zero count discrepancies. Another 126 first presentations had no vote. Of the 5,094, 2,528 compared items in the same site half and met the split. Earlier usable history averaged 3.51 decisions. Exchanging it cost just 0.20 points [−0.44, 0.84]. Conditioning on the published consistency screen can favor repeatable judgments.

## Why the measured gain is credible within this experiment

The [Reinecke and Gajos study](https://kgajos.seas.harvard.edu/papers/reinecke14visual.pdf) has two responses for the same website by the same participant. The [archive](https://github.com/calista-ai/website-aesthetics-datasets/tree/b45fb864e819425f5dbf43023c7c2000484b8822) has 441,478 records. We used 371,770 after dropping 69,076 for missing Webby pictures, eight outside the 1–9 scale and 624 ambiguous matches among the remainder. We used no demographics. The study's aggregate observations had already featured in the Calista transfer study. No directly supplied means or ranks enter this new person-level predictor. This is a new split inside an existing study. The public pretraining history of the vision sensor cannot exclude image overlap.

1. [Recount code](recheck_people.py) independently enumerated all same-person comparisons. The 398 site means computed from raw responses exactly matched their separate archive. A new reconstruction hid both responses for every query website for **every** participant before any fit. Its largest discrepancy from the stored personal estimates was zero in both directions. An audit also confirmed that no close-copy group crossed the split.
2. Within each person's held pages, 67,642 pairs had equal Y responses. Every remaining pair counted, including predicted ties at half credit. The person's other rating X, used only after prediction, agreed with Y 86.33% of the time at half credit for X ties. Agreement was 92.08% on the 251,344 pairs decisive twice. These are repeatability controls. They do not prove any upper bound.
3. [Code ratings](../readability/README.md) came from the earlier Dorn archive. The first column is a participant identifier. It is never treated as a response. Preserve the 6,080 ties and compare within the same language only. The test uses 360 snippets grouped into 332 families by exact content, structure and near duplication. Static measurements do not check functional correctness.

## Decision

The ten-point superiority requirement remains unmet against the stronger population comparator. These observations also lack a blinded assessment of craft, project fit, personal liking and strong creative departures on the same projects. [Chapter 4 remains open](../../intent/contract.md). Project scope belongs in memory. A human override supersedes the chosen direction within its scope and leaves the earlier evidence intact.

[Method and split](repeated.md) · [Learning code](repeated.py) · [Scoring code](response_score.py) · [Rating audit](taste-audit.json) · [Code implementation](code_people.py) · [Direct comparison](pages.py)
