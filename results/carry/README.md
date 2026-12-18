# Can Forma keep reasoning across restarts?

15 December 2026 · [Try it locally](../../README.md#continuous-reasoning-preview) · [Decision](../../PLAN.md#continuous-reasoning-decision) · [Audit](audit.json)

**Memory fixed a specific failure. The system can now keep a good program that a fresh search loses. It did not improve generalization reliably.** After a harder check, the retained and restarted policies each solved seven functions on the first new cohort. The second cohort favored scratch by one after stress. No production weights or active project files were changed by the predictor.

## What changed

The [reasoning journal](../../forma/carry.py) saves a bounded set of up to 64 provisional programs per task, a record of refutations and, optionally, up to 24 reusable fragments. A checkpoint is identified by its content digest and linked to its parent. The key binds the subject, policy, evidence prefix and engine version. A different scope, modified prefix or corrupt state cannot resume that checkpoint. The [project preview](../../forma/carry_trial.py) finds the longest compatible prefix and starts a separate branch if necessary.

New observations force earlier programs to face all current evidence. A contradictory value and an inability to evaluate are recorded separately. A surviving program can compete with fresh proposals even if the new search cannot reconstruct it. In the build condition, pieces of failed and surviving programs also enter search and up to 96 local edits can be tested. The ranker can still choose the wrong survivor. The journal stores bounded hypotheses and their evidence, not an unrestricted background agent or a continuously retrained network.

## Comparison with starting over

[Prospective method](../../studies/CARRY.md) · [Evidence selection](protocol.json) · [Results](scores.json) · [Task ledger](ledger.json)

The frozen student from [mixed induction](../induce/README.md) was identical in all conditions. Starting over means forgetting only the current subject's prior reasoning. It retains the same general training, operator vocabulary, scoring function and cumulative examples as the other conditions. A restart is a fresh Python process at every checkpoint. The identical two-observation result is computed once for all conditions.

The owner used previously excluded functions from [The Algorithms Python](https://github.com/TheAlgorithms/Python/tree/9059f70e80e3be3c987b9e7c20d63f5053b0d440). These are new functions from a previously used repository. Of 423 potential subjects with two or three supported public examples, 242 qualified for isolated execution, 146 reproduced the published observations, and 121 supplied enough further checks. Exact training observations, conflicts, duplicate tables and previously used subjects were excluded. The predictor received no task name, implementation, file path or category. The guest ran isolated functions to obtain observations. Additional synthetic inputs may violate unstated preconditions. Neither reference behavior nor public examples are a full specification.

| Cumulative observations | Restart | Retain complete hypotheses | Retain, reuse fragments and edit |
|---|---:|---:|---:|
| 2 | 8 | 8 | 8 |
| 4 | 10 | 11 | 10 |
| 8 | 8 | 9 | 9 |
| Wrong proposals at 8 | 17 | 17 | 18 |
| No proposal at 8 | 96 | 95 | 94 |
| Tasks with a passing option at 8 | 10 | 11 | 11 |

Every pass required the printed Python to satisfy the entire bounded table. The same 3,331 final calls remained hidden through all three rounds. The visible example count changed, but neither the denominator of 121 nor the set of grading calls changed. Grading only the untouched tail gave the same pass totals. The guest also checked candidate programs that looked correct in the internal evaluator to estimate coverage. The resulting ceiling describes retained options, not all programs the language might express.

The retain condition gained two tasks and lost one against restarting. That difference is inconclusive. The 61 tasks with no training input in common yielded four passes against three. All 121 tasks had varying outputs. On the 92 tasks with at least 20 held checks the counts were eight versus seven.

### What was retained

At the last update, retention rechecked 1,390 hypotheses. New evidence contradicted 1,003, another 39 could not be evaluated, and 348 survived. Of the survivors, 103 had fallen out of that round's search. Across the 11 tasks with an earlier passing option, the scratch search dropped 63 distinct task–program pairs, losing every passing option on one task. Retention lost zero of these earlier passing pairs. Several programs can implement the same behavior on observed calls.

The build condition rechecked 1,450, injected 635 fragments and attempted 2,880 edits. Only three edited candidates matched the visible calls. Reuse did not beat the simpler retention policy overall.

### Budget and runtime

The cap was 4,000 expression proposals per task per round. Retesting and local edits were charged to the same cap. At eight observations, scratch spent 438,799 attempts, retain spent 438,920 and build spent 439,381. The separate ranking simulations numbered 9,312, 10,596 and 10,680 respectively. Equal caps do not guarantee equal wall time. The corresponding summed worker times were 59.2, 61.2 and 60.1 seconds. Histories have overhead. Four workers evaluated each round. The main and replay runs overlapped, so these timings are not clean speed benchmarks.

## Why generalization remains poor

**1. Most tasks lack a passing program.** At the last checkpoint the retention policy held on 95 tasks. On another 15, every retained candidate failed later. Only two tasks had a passing candidate that the selector missed. A perfect selector over those recorded options could have raised nine to eleven.

**2. Search can fail even with complete evidence.** A separate [post-score diagnostic](diagnostic.json) exposed all observations to the frozen search. It fit 12 of 121. It recovered two tasks and lost one previously covered task. Across both attempts, 108 subjects had no verified fit. This diagnostic is deliberately in-sample and earns no benchmark credit. It cannot separate limits of the program representation from search pruning, computational budget or noisy evidence. It does show that a lack of examples alone cannot explain the failures.

**3. Stability can preserve a false rule.** On the abbreviation task, Forma retained a substring check. It fit the initial observations, then failed on a new correlated input. Of the 121 subjects, 118 supported additional stress checks totaling 4,336 calls. Restarting retained seven of its eight passes, and both memory conditions retained seven of nine. All earlier successes were among the subjects tested again. We fed each of the two failed retained programs a concrete counterexample in a separate replay. Both were removed from the live set. We did not count the remaining alternatives as correct. [Stress results](stress.json) · [Refutation checks](smoke.json)

**4. Partial computations did not reliably transfer.** The [follow-up policy](../../forma/continuum.py) retains up to 32 intermediate calculations even after an unsuccessful search. It also considers exact affine relations and recursive partitions. Both conditions in this follow-up use the enhanced solver. Comparisons across the two studies do not isolate one component.

A separate [predeclared cohort](../../studies/CARRY_PARTIAL.md) used 51 other previously excluded functions, each starting with one original public example plus generated observations. It reserved 1,394 final calls. On this cohort, scratch and persistent each solved five at eight observations, with eight incorrect offers each. Each won one case over the other. On 1,911 additional calls covering 50 subjects, scratch retained five passes and persistent retained four. On the earlier, already opened 121 functions the enhanced version reached nine versus seven. That result is exploratory. [Second cohort](sparse/frontier-grades.json) · [Opened cohort](frontier-grades.json)

## The earlier subset-XOR discovery

In the [known-task replay](replay/scores.json) on 174 already exposed CodingBat and LeetCode subjects, scratch, retention and build solved six, eight and seven respectively at eight observations. The same 7,395 later calls were used across policies. This is a regression test, excluded from the new-task totals.

The subset-XOR formula was correct at four observations. At eight, scratch no longer returned it. Both memory policies kept it. The disk-backed journal recovered the exact [previously verified Python source](../induce/subset_xor.py) after reopening. This is the concrete continuity problem the change fixes. It does not imply the student has become generally capable of discovering such algorithms.

## Reproduction and safeguards

From the Forma directory, run the following in PowerShell.

~~~powershell
python -B -m studies.carry_audit
python -B -m studies.carry_smoke state
python -B -m studies.carry_smoke project
python -B -m studies.carry_grade new report
python -B -m studies.carry_grade replay report
~~~

The [manifest](manifest.json) records 110 file digests. The [audit](audit.json) covers 2,961 decisions including replay, checks evidence prefixes and parent links, compares new task identities with those in the previous mixed study, and tests for training-row overlap and refuted programs returning. Local process separation and immutable receipts are procedural controls. The data are not secured by an external evaluation service. Both new cohorts are now exposed. Preserve earlier receipts when running new experiments.

The [ferry preview](demo.json) resumed two prior calls, returned multiplication after a separate guest check, and held on a protected file. The optional CLI stores state under state/carry/projects without changing project code. Its request reader is separate from the anonymous tests. The default preview uses retention. Fragment reuse requires the experimental --build option.

**Next priority.** Measure which verified programs are expressible but pruned by search. Compare a larger budget and a more expressive representation independently on new executable tasks. Use input generators that respect real preconditions and challenge plausible alternatives. Increasing memory capacity alone is unlikely to resolve the main failure.
