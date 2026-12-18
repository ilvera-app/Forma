# Preference, test results and the decision to withhold

13 December 2026 · [Original protocol](protocol.md) · [Frozen forecasts](locked.json) · [Preference scores](results.json) · [Chapter review](../conditional/README.md)

**A working counterexample changed the decision more reliably than the learned preference.** The model missed the independent preference target. A code test can disprove a candidate under its tested conditions. Two passing candidates still leave room for disagreement about quality, fit and taste.

## Human preference transfer

| Test | Learned choice | Popularity | Convention | Other comparison |
|---|---:|---:|---:|---:|
| Websites, 6 briefs | 47/60 | 44.5/60 | 16/60 | Supplied rubric 49.5/60 |
| Python | 80/145 | 65/145 | 67/145 | Longer program 89/145 |
| Pooled | 127/205 | 109.5/205 | 83/205 | Equal-domain model average 66.75% |

The [frozen model](fit.py) received paired structural measurements, without chooser identities or held-out labels. Score ties get half credit. Pooled agreement was 61.95%, 8.54 percentage points above the stronger of the two designated controls. The targets are 70% agreement and a 10-point advantage. Both are missed. Grouping by brief for sites and task for code gives a 95% resampling interval of 51.2%–70.9% for agreement and −2.2 to 18.6 points for the advantage. Multiple participants may have judged more than one case. [Scores by project and comparator](results.json)

**Websites.** The [Contra Labs Frontier Design Benchmark](https://huggingface.co/datasets/contralabs/Frontier-Design-Benchmark) supplied the votes and released source files under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). I extracted numeric markup and CSS features from 191 site outputs, trained on 60 votes on five other briefs and reserved 60 votes on six briefs. No site code was run. On 32 comparisons containing a strong stylistic departure by the protocol's proxy, the model got 26. This proxy uses the supplied design rubric. The rubric alone scored 49 wins and one tie overall. The learned score assisted by rubric features got 46 of 60.

The [builder control](controls.json) changes the conclusion. Replacing every held-out site with another site by the same builder on a different brief still gave 76.80% mean agreement, compared with the original 78.33%. Of 2,500 shuffled comparisons of the whole panel, 1,179 reached or beat the original. The result is compatible with recognizing a builder's typical output. It does not show that the learner assessed the actual project. The [separate screen experiment](../vision-check/README.md) reached 53.46%.

**Python.** [LMSYS Arena](https://huggingface.co/datasets/lmarena-ai/arena-human-preference-55k) provided the training comparisons. The [partition](partition.json) kept 738 of 1,155 candidate pairs after domain, length, tie and duplicate exclusions. The evaluation used all 145 released preference pairs from [Amazon CodePrefBench](https://huggingface.co/datasets/amazon/CodePrefBench) under [CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/) for local noncommercial research only. No Amazon example entered training.

**Correction to the pre-test assumption.** The [paper](https://arxiv.org/abs/2410.03837) describes the selection and shuffling procedure. Inspection after grading found that 38 rows included a raw tie. On the other 107 the model matched 58 published targets. Raw non-tie annotation letters point in the opposite direction from the supplied target on 63 of 145 rows. The order used when those letters were collected is unverified. I kept the original gt_choice index used by the [official evaluator](https://github.com/amazon-science/llm-code-preference/blob/main/codefavor/evaluate.py). The original protocol's claim of unanimous untied judgments is unsupported. No relabelling or removal improved the grade.

These existing studies did not separately supply personal liking, fit and craft on a common prospective cohort. The control for project convention is a proxy. Their ratings do not qualify Gate D.

## Do the preferred solutions work?

[Behavior protocol](behavior.md) · [Compatibility change](crosscheck.md) · [Complete exclusions](expanded-results.json) · [Two-test challenge](controls.json)

Among the 145 preference pairs, 67 tasks matched the public instructions in [Cohere Labs LBPP version 1](https://huggingface.co/datasets/CohereLabs/lbpp/tree/831056c518cc43908736663aa8a330b6bd384b01). The other 78 came from BigCodeBench and were outside this execution study. Each check ran in a fresh bounded [Wasmtime](https://docs.wasmtime.dev/security.html) instance with a [CPython WASI build](https://github.com/brettcannon/cpython-wasi-build), a read-only standard library and no host program execution of submissions.

The first run produced 26 complete tasks. An explicit alias between the function name requested in the task and the test import added 23. A capped retry with four times the fuel and unambiguous spelling normalization raised this to 51. No implementation body or assertion was rewritten. Thirteen had unsupported dependencies or constructs. Three remained incomplete. The test reference had to pass every case.

- Of 51 complete tasks, 18 had one passing solution, 18 had two and 15 had none. Among the 18 with only one passing solution, the model chose it 7 times, the published preference 15 times and longer code 13 times.
- The initial evidence policy corrected 11 choices and withheld 15. Checking an answer on the same examples used to select it cannot demonstrate generalization.
- On a retrospective split, show only the two examples chosen first by the original short/long priority policy. Both candidates failed that screen in 13 tasks. On the 38 retained tasks, the preferred solution passed the remaining examples 29 times before filtering and 36 times afterwards. Applying the same screen to longer code and to the published preference also yielded 36/38. The two escapes were LBPP 117 and 139. The shared gain comes from checking.

## New transfer onto 660 correctness comparisons

[Predeclared comparison](transfer.md) · [Frozen input and method](transfer-lock.json) · [Decision digest](transfer-digest.txt) · [All results](transfer-results.json)

The separate CodePrefBench correctness collection has two pairs on each of 330 tasks. The labels come from execution against enhanced tests according to [Liu et al.](https://arxiv.org/abs/2410.03837). I used original [HumanEval](https://github.com/openai/human-eval) and [MBPP](https://github.com/google-research/google-research/tree/master/mbpp) base suites to make decisions. These can overlap the benchmark's testing process. No enhanced cases or labels were used to select a candidate. The original prediction file was locked before grading. No normalized exact match of a prompt or candidate with the earlier training or preference evaluation was found. This does not exclude semantic overlap.

523 pairs had usable base observations. The exclusions were 108 mismatched interfaces, 11 incomplete measurements, 10 unsupported pairs and 8 failed reference checks. Four pairs had no passing solution. The initial policy picked the preferred survivor when both passed.

| Strategy | Before checking, all 660 | After checking, 519 selected | Forced guess on all 660, including withheld |
|---|---:|---:|---:|
| Learned preference | 301 | 437 | 493 |
| Longer program | 249 | 424 | 465 |
| Shorter program | 411 | **474** | **574** |

The initial model's 437/519 is 84.2% with a 95% interval of 80.4%–87.9% resampling tasks. Looking at the preferred program first would have avoided 327 of 1,046 candidate invocations on the 523 complete pairs, with identical initial selections. The shorter-first control would have saved 356. These counts reconstruct short-circuiting from the full observations. They exclude reference validation, failures of the setup and host time. The later stricter rule needs both outcomes.

**Every one of the model's 82 incorrect selections occurred when both candidates passed.** Among those 140 pairs, the learned score was right 58 times. The shorter code was right 95 times. In the 379 pairs with exactly one survivor, the survivor agreed with every published target. A simple filter using parse success and abstaining on unresolved ties already made precisely these 379 correct selections. Do not credit the preference model for that result.

## Revised policy and its counterexample

[Post-trial decision](challenge.md) · [Implementation](challenge.py) · [Results](challenge-results.json)

Preserve the model's opinion, but use an observed difference to make a technical recommendation. Withhold when both pass, both fail or evidence is incomplete. On the 108 excluded interface mismatches, use only a literal assertion in the request itself when supported. That added 59 matching choices, with 32 ties, 16 unsupported examples and one incomplete result.

The revised rule agreed on **438 of 438 selections from 660 pairs**, spanning 258 tasks. It withheld 222. This was developed after the first grades and uses a benchmark designed to contrast one working and one failing solution. It cannot certify untested behavior or pass the human preference gate.

On the LBPP two-example screen the same policy selected 17 of 51. **One failed on a later case.** On task 117 one candidate failed immediately. The other passed the two visible examples and failed another. Neither solution was correct across the complete published set. Rotating through every two-case subset with equal weight per task gave 95.64% conditional success. This is the reason the [connected reader](../conditional/evidence.py) records the exact evidence and never marks a survivor generally correct.

## Repeat the checks

Python 3.12 on CPU. Private inputs and local package copies are excluded from distribution. The local vendor folder has DuckDB 2.0.1, Wasmtime 51.0.0 and PyArrow 26.0.1. The workspace supplies NumPy and scikit-learn. The following commands reuse the pinned files.

~~~powershell
python -B score.py
python -B behavior.py --audit
python -B crosscheck.py
python -B controls.py
python -B opinion.py
python -B transfer.py grade
python -B challenge.py
~~~

For a full execution replay use behavior.py, adapter.py, coverage.py, transfer.py predict and challenge.py --observe. Run these where the pinned local research data are available. For fresh setup in a separate clean research copy, inputs.py, sites.py, partition.py and fit.py create the first inputs and lock. checks_data.py acquires the original checks and runtime. behavior.py --pin and transfer.py prepare create the subsequent locks. Keep the public study terms and provenance with the data. A regenerated trial is distinct from the original frozen comparison.
