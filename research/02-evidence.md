# How much do we know?

12 December 2026. We recounted saved data and inspected examples. We did not rerun training or the formal proofs. Run `python Forma-research/recount.py` from the workspace root to repeat the counts below.

## Recounted from saved data

### Equivalence and engineering quality can diverge

[Migration table](../e2e/SUMMARY.md) · [Example report](../e2e/out/color-diff/MIGRATION_REPORT.md) · [Prover assumptions](../pr4/TRUST_ADD.md)

Across 20 libraries, 133 of 181 functions had clean translator replay, 99 had clean typed results, 69 received PROVEN and 113 passed the engineering gate. These supersede the older STATE totals. We joined the proof verdict and gate flag for each function in the 20 graph files.

| Verdict | Gate passed | Gate failed |
|---|---:|---:|
| PROVEN | 52 | 17 |
| Other | 61 | 51 |

The gate checks additional conditions such as formatting and lint. Equivalence is relative to the model, declared types and trusted operations. A proof can preserve an original bug. The benchmark was used during development. These counts establish neither success on whole repositories nor the contribution of learning.

### Search helped unevenly

[PROJ4 report](../fork_az/guided/proj4/REPORT.md) · [Recorded runs](../fork_az/guided/proj4/out/wish4.jsonl)

Of 225 selected runs, 198 ran with at least one target. The five requests were prepared. Packages were held out, although similar functions had appeared before.

| Request | Runs | Rule | Rule and search |
|---|---:|---:|---:|
| Unicode letters | 23 | 2 | 2 |
| Grapheme splitting | 67 | 19 | 62 |
| Word normalisation | 8 | 0 | 0 |
| Case mapping | 90 | 82 | 89 |
| Empty input | 10 | 10 | 10 |
| Total | 198 | 113 | 163 |

Grapheme splitting accounts for 43 of the 50 extra successes. The experiment tells us that search can improve a prepared solution. It leaves open how to discover the request, judge or strategy.

### A single counterexample can overturn a summary

[JUDGE1 progress](../fork_az/guided/judge1/progress.md) · [First verdicts](../fork_az/guided/judge1/out/judge_dev3.jsonl) · [Follow-up](../fork_az/guided/judge1/out/oracle_dev3.jsonl)

Join by cid. Of 43 selected development follow-ups, 24 had an earlier SAME verdict. Eleven of those have a recorded difference. CT22 produced 9 and 81 on the strings “0” and “9”. The remaining 13 have no separating input in that run. This selected sample is unsuitable for estimating the general error rate. Later tuning used development examples. We found no final held-out verdict in this output folder.

## Findings from earlier reports

| Study | Finding and limit |
|---|---|
| [TRIAD1](../fork_az/guided/triad1/REPORT.md) and [TRIAD2](../fork_az/guided/triad2/REPORT.md) | The three roles operated in small exact circuit worlds. Experiments helped the solver. Neither study established a benefit from the learned teacher. |
| [BIG1](../fork_az/guided/big1/REPORT.md) | Human preference depended heavily on code length, with opposite tendencies for fixes and refactors. The combined judge missed its transfer targets. |
| [LAD3](../fork_az/guided/lad3/REPORT.md) | Reuse and retries reached 13–14 of 18 tasks across five orders with a hand-tuned filter. The automatic filter reached 7 in the main order. Count human selection and extra retry time. |
| [REAL1](../fork_az/guided/real1/REPORT.md) | Many functions needed package context. Functions with matching outputs on a few probes often diverged later. Use similarity for retrieval and demand further evidence for substitution. |
| [GC4](../gc4/REPORT.md) | The earlier approach found 0 of 16 real bugs. Performance on planted changes had been misleading. |
| [Zoom experiments](../worldmodel/VISION.md) | Exact indexing helped locate affected items in a toy hierarchy. Real project-wide parallel revision remains open. |

**Research priority.** Keep observation, assumption, judgement and proof distinguishable as information travels through the system. Then measure whether shared experience changes useful decisions on unfamiliar projects. The cost of verification and the contribution of human-written tools belong in that measurement.
