# Which problems were worth practicing?

14 December 2026 · [First plan](practice.md) · [Frozen choices](dev-practice-forecasts.json) · [Development results](practice-dev.json) · [Grader](assessment.py)

The proposed teacher preferred problems where two plausible programs would differ in the fields that might affect the answer. It chose one question out of ten, requesting the published label only afterward. Selection used the same seeded prefix and candidate groups across schedules. The result is a **rejection of the proposed advantage** at development. The strongest comparison was ordinary uncertainty, measured by entropy of complete programs.

| Practice | Exact program | All effects | New schema, exact | New schema, effects |
|---|---:|---:|---:|---:|
| Unchanged predecessor | 77.68% | 86.05% | 77.25% | 84.39% |
| Earlier examples only | 77.73% | 86.22% | 77.07% | 84.37% |
| Random | 78.75% | 86.85% | 78.29% | 85.20% |
| Random with extra compute | 78.73% | 86.85% | 78.38% | 85.28% |
| Shuffled proposed scores | 78.76% | 86.80% | 78.33% | 85.20% |
| Program entropy | 79.79% | 87.58% | 79.11% | 85.88% |
| Proposed without old replay | 79.75% | 87.75% | 79.27% | 86.02% |
| Proposed teacher | 79.81% | 87.79% | 79.28% | 86.05% |

Five seeds each made 8,421 forecasts. Each score is a mean of the separately trained models. They share the same 2,630 table groups. This is not 42,105 independent examples. The second decision uses the identical chosen program to forecast which single-column substitutions change the output, including empty impact sets. All 8,414 supported labels and 53,330 changed tables were compared with an independent SQLite interpreter. Seven unsupported measurements count as failures. No label became a user judgment.

Against random practice the mean differences were +1.055 and +0.936 percentage points, with positive paired 95% resampling limits. Against entropy the respective gains were +0.014 points (−0.234 to +0.254) and +0.204 points (−0.019 to +0.421). Two of five seeds improved both decisions. The lower limits and seed rule failed. The original weights remain available. No update was promoted.

The grader's first independent check of familiar schemas disagreed on 17 development items. It had included 601 unreferenced tables that came with the training catalog. Only 17,984 of 18,585 catalog entries were actually referenced by training records. Recomputing the exposure flags from those records agreed with the original split on all development items. There are 2,737 cases with unseen schema and 2,736 after also removing other documented overlaps. The [predictions](transfer.py) and the original split were unchanged.
