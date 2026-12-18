# One score for two decisions on real software changes

14 December 2026 · [Protocol](protocol.md) · [Frozen choices](final.md) · [Results and project intervals](results.json) · [Diagnostic](sensitivity.json) · [Architecture](../design.md)

**Reject the shared learned correction. Keep the underlying history, links and ability to ask different questions.** The first decision was which test to read first. The second was which change to investigate when a test failed on one of two changes. A cross-project simple combination found failures in fewer reads. A tree trained to predict test outcomes had the strongest second point estimate, but its apparent transfer could involve the supplied test roster.

## Unopened project panels at the time of the lock

[RTPTorrent v1.1](https://zenodo.org/records/4046180) provided the observed Travis jobs, test records and commit associations, used here under CC BY 4.0. [Source selection](source.json) and [retained counts](census.json). Of 23,112,540 raw test rows, 236,020 had no execution or an incomplete record. From 110,126 job identities, the procedure set aside 50,398 with no observed commit mapping, 33,108 repeated commit sets and 1,222 without an identifiable path. It retained 25,398 jobs with 5,804,928 class observations. 48 retained jobs had some commits without an observed path. Commit groups and job identifiers are imperfect history. Job order is an observation policy, without an assertion of actual completion order.

All 20 projects contributed to the partition, with 8 used to fit, 4 for development and 8 for evaluation. Two panels share an upstream data release. After the warmup, evaluation included 9,765 jobs and 1,008,338 observed class outcomes with 3,761 failures. The two primary decisions were measurable on 1,559 jobs and 431 pairs of changes with 874 different class outcomes. Only 2 pairs were informative on the smallest project for that decision. The table gives equal weight to each of the 8 projects.

| Method | Passing tests outranked by first failure | First check hits | First five hit | Checks to first failure | Change choice | Brier loss |
|---|---:|---:|---:|---:|---:|---:|
| Random order | 60.40% | 12.66% | 29.79% | 62.93 | 50.00% | .2500 |
| Smoothed test history | 81.37% | 47.08% | 68.36% | 10.21 | 50.00% | .0114 |
| Simple mix | **83.34%** | 49.06% | 67.51% | **9.11** | 46.68% | .0209 |
| Five-seed shared correction | 82.15% | 50.40% | 67.12% | 10.21 | 53.45% | .0205 |
| Same model without history | 44.73% | 8.16% | 24.82% | 110.53 | 53.45% | .1245 |
| Scrambled association | 78.99% | 46.71% | 63.91% | 13.03 | 48.05% | .0537 |
| Original shared neural model | 74.28% | 23.97% | 49.40% | 22.41 | 53.09% | .0117 |
| Outcome tree | 82.82% | 43.12% | 62.88% | 13.86 | **66.12%** | .0114 |
| Specialist trained for change choice | 62.90% | 24.63% | 48.47% | 75.81 | 62.66% | — |

A random order can beat half of the passing classes when several failures occur together. The column measures the position of the **first** failure, giving appropriate expected credit to ties. It is not test accuracy. The first-five and first-hit columns do not determine elapsed time.

## Decision against the stated rules

The primary ordering loss against the simple mix was 1.19 percentage points, paired project 95% interval −2.11 to −0.30. Both panels lost. The change decision trailed name similarity at 54.90% by 1.45 points, interval −7.90 to +2.67. Both panels missed their strongest simple or removal control. None of the five individual seeds cleared the combined comparison. One eighth, one quarter, half and all training examples scored 82.54%, 82.58%, 82.19% and 82.15% for ordering. The extra observations available here did not rescue this representation. This leaves both data diversity and more informative supervision as possible directions.

The [identification result](identification.md) predicted two invariances. Removing the constant job shift leaves test ordering unchanged. Removing the pure test prior leaves the comparison of changes unchanged. Both held in every final project. This explains why learning to rank on one axis can leave the other axis undetermined. Require outcome supervision that separates the relevant alternatives. A shared record format does not imply a single ranking head.

## Checking for a shortcut

The 66.12% result for the tree is exploratory. Its advantage against the strongest simple score has a 95% interval of −4.96 to +25.77 points. The roster of tests that **actually ran** could already reflect an interrupted job. Freezing the input roster count to a common value reduced change choice to 61.18%. On 100 pairs with exactly the same rosters across seven projects, the tree scored 50.41%, the proposed model 48.01%, and the direct specialist 54.79%. These subsets differ in more than roster size. The diagnostic establishes a risk, without isolating its cause. A new evaluation needs a pre-run test manifest and more independent changes. No method is promoted.

[Post-evaluation checks](sensitivity.py) removed future identities and reversed the class index for the first withheld block of every project. Maximum absolute feature difference was below 0.000002. All eight invalid history slices were rejected. Exact tie calculations matched enumeration. Repeated inputs in the earlier neural history-only control differed on 68 scores by at most 0.00000000746. As specified before forecasting, those duplicates share the first bit pattern from that class and block. The primary method did not change. The roster and path selection assumptions remain.

## Resources and reproduction

[Locked files](lock.json) and [forecast hashes and timings](forecast.json). The baseline comparison reproduced the development traces and results exactly. Its repeated fit plus development scoring took 1,038.4 seconds. The final feature windows took 82.54 seconds, the original prediction set 37.91 seconds and the smaller models 13.79 seconds, for 65 saved forecasts per observation. Process peak was 874.93 MiB for bulk scoring. These are shared-host idle-priority times and include queueing. The earlier preparation, development searches and download times are only partly instrumented. No real-time or end-to-end speed claim.

For an existing local copy, run final.py grade and sensitivity.py with Python and normal assertions. Each checks the source, fitted model and forecast pins. Reproduction from scratch needs the [source](source.py), [collector](collect.py), [preparation](prepare.py), [historical views](views.py), [development baselines](develop.py), [rebuild](rebuild.py), [relative](transport.py), [monotone](anchored.py) and [two-supervision](identify.py) experiments. Use fresh directories for new locks. Never load a third-party pickle. The fitted comparison is a private artifact generated locally and pinned in this trial. The observations and intermediate artifacts stay under raw.
