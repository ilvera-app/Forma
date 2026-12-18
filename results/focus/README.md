# What Forma learned and what it still misses

15 December 2026 · [Try the read-only preview](../../README.md#read-only-experiment-with-independent-checks) · [Decision](../../PLAN.md#decision-after-the-independent-transfer-tests)

**Keep the current agent active.** The intent reader improved on this test. Parallel execution preserved decisions. Training has yet to produce a reliable coding advantage over choosing the shortest matching program. Additional real observations were more valuable than changing the selector. A longer run on the same lessons is a poor use of compute.

## Where the bottleneck moved

On 192 exposed development tasks, 99 had no program matching even the visible examples. Another 24 had no survivor. Selection or printing lost 16 and the current search selected 53 survivors. Just 34 tasks had both correct and incorrect matches. These [Python](diagnosis-first.json) and [Ramda](diagnosis-cross.json) replays use today's printer. The original grades stand.

The [new teacher](../../studies/focus_teacher.py) learned to prioritize operations from changes in the inputs and outputs. Of 4,964 examples, 4,709 were simulated and 255 were views of fit tasks whose programs could already be explained. The [loss](action-model.json) fell from 4.17 to 0.89. This training favors tasks expressible in the existing vocabulary. The [survival model](risk-model.json) learned from 51,508 candidates. Its confidence estimator used the chosen answer on 578 separate simulated situations. The training collection included 167 real and 2,915 simulated situations with matches. Empty searches held automatically. The 414 real tasks come from the old training partition.

The second [corrective teacher](../../studies/falsify_fit.py) used only real fit examples to compare programs matching the same observations. It learned from 9,714 preference pairs, but these came from just **104 distinct tasks** with discriminating evidence. It shares the first teacher's search. It has no new way to express a missing solution.

## Test 1 · Four new utility libraries

[Prospective method](../../studies/FOCUS.md) · [Uncertainty and assistance rules](../../studies/UNCERTAINTY.md) · [Sources](data.json) · [Frozen proposals](coding-freeze.json) · [Scores](scores.json) · [Task ledger](tasks.json)

The study extracted direct literal assertions from [es-toolkit](https://github.com/toss/es-toolkit), [Remeda](https://github.com/remeda/remeda), [Underscore](https://github.com/jashkenas/underscore) and [Just](https://github.com/angus-c/just). It tested generated Python against those examples in a restricted guest. It never executed those JavaScript libraries. This measures a narrow translation of their examples. Type differences, partially extracted inputs and weak examples limit interpretation.

All methods received two observations, no names or descriptions, and at most 420 expression attempts. Every later call had to pass. Empty searches count as unsolved. The guest checked 2,671 distinct proposals within tasks across 16,711 calls.

| Policy | All 133 | 58 new names | 112 with multiple later calls | Tasks with any survivor |
|---|---:|---:|---:|---:|
| Previous search, shortest | 24 | 11 | 16 | 48 |
| Previous search, learned | 23 | 9 | 17 | 48 |
| New search without action learner, shortest | 24 | 11 | 16 | 48 |
| Learned search, shortest | **26** | **13** | **17** | **51** |
| Learned search, learned selection | 23 | 11 | 15 | 51 |

The learned search found options on 83 tasks. On 32 of those every option failed later. Of 51 tasks with a survivor, ranking missed 28. Against shortest on those same candidates, ranking won four and lost seven. The trained search used 55,555 attempts, with 19,140 additional counterfactual evaluations for ranking. The previous method used 55,860 attempts and 14,946 probes. The equal search cap does not imply equal total computation.

### Does it know when it is wrong?

The fixed 0.75 threshold represents a wrong-answer cost three times the reward for a correct one. The new confidence estimator accepted 11, of which **four passed and seven failed**. Average predicted confidence was 85.7%. Among proposed answers its Brier error was 0.260 versus 0.248 previously, where lower is better. Its ranking of correct above incorrect answers had an AUC of 0.608 versus 0.600. These two comparisons cover slightly different proposed sets.

Among the 81 tasks with both methods offering code, the 11 highest-confidence new choices had four successes, the previous score had five and selecting the 11 shortest first candidates had six. At coverage 40 the counts were 12, 13 and 16. The threshold failed as a release safeguard.

In a separate assisted test on 85 tasks, 48 had a proposed question and 22 changed selection. An extra reply to the question with largest disagreement resulted in 19 passes on untouched final calls, versus 17 with the first question and 19 with no question. The assisted methods had access to additional inputs and an answer. These results are excluded from the main table.

## Test 2 · Real correction and independent project checks

[Follow-up contract](../../studies/FALSIFY.md) · [Source hashes](challenge.json) · [Frozen rankings](review-freeze.json) · [Decisions](decisions.json) · [Scores](challenge-scores.json) · [Task ledger](challenge-tasks.json)

After opening the first test, the corrective model was frozen before extracting 402 [The Algorithms Python](https://github.com/TheAlgorithms/Python) tasks and 121 [Exercism](https://github.com/exercism/problem-specifications) canonical tasks. Only supported literal calls with at least four distinct inputs were retained, one signature per subject. All three methods used the same learned search with 219,040 total attempts. The guest checked 4,469 programs and recorded 33,307 call results.

The first choice saw only two examples. Verification could then reveal one to three additional examples, 1,138 in total. The verifier took the first candidate in the frozen order passing all revealed calls. Selection had no access to the 1,675 final results. The primary table requires **all published observations** in either condition, including both the checks and the final calls. A blocked or unsupported answer earns no pass.

| Method | First choice passes all | After checks passes all | Wrong after checks | Passes after checks on 480 new names |
|---|---:|---:|---:|---:|
| Shortest | 55 | 69 | 39 | 58 |
| First learned ranking | 55 | 72 | 36 | 61 |
| Corrective ranking | 56 | 70 | 38 | 58 |

Only 230 of 523 tasks yielded a proposal. Another 154 had no correct candidate, leaving just **76 solvable from these candidates**. All three verification policies kept 108 answers. The corrective policy rejected 152 first choices, including 143 concrete contradictions and nine incomplete checks. It recovered 14 full passes. On Exercism alone it solved 7 of 121 after checks. On the 180 tasks with at least two final calls it solved 17, versus 16 for shortest.

A different comparison evaluates just the initial examples and untouched final calls. Shortest passed 85 before checks and 69 afterward. The first learned ranking went from 84 to 72 and the corrective one from 87 to 70. This drop matters. Of the 152 blocked corrective answers, 31 would have passed the final calls alone. A partial suite can miss contradictions. The 56-to-70 improvement counts all examples and includes the benefit of extra information.

For example, the first corrective choice for binary multiplication fit both initial examples by returning the second argument. A later check disproved it. Multiplying the minimum and maximum of the two arguments passed the remaining calls. Conversely, an expression counting distinct list elements passed a complex-magnitude exercise because every expected output was five. Examples alone cannot certify the intended behavior.

### Audit after opening

[Overlap audit](audit.json) · [Strict audit](strict.json) · [Stress test](stress.json)

No entire training table repeated. Individual observations did overlap. Against the 414 real fit tasks, 22 of 133 and 129 of 523 shared at least one pair. Two tasks in the second test shared both visible observations with a real training example set. One task's rows all occurred across training. The stricter audit excludes any matching complete input–output pair from real fit, recorded action simulations or regenerated risk scenarios. It also removes the sorting directory in the second test. These are exploratory subsets. They do not establish that the remaining tasks are semantically unrelated.

* On the 53 remaining first-test tasks the new learned ranking passed 7 versus 9 for shortest in the same search.
* On the 231 remaining second-test tasks, shortest and corrective both passed 14 before extra checks and 17 after. The first learned ranking passed 13 and 18.
* On the second test the original confidence gate passed 41 of 49 selected tasks, including 30 of 32 in the sorting directory. Outside that directory it passed 11 of 17. The score belongs to the first learned ranking. The other rankings were also measured on that same selected subset.

For a separate stress test, 94 Python proposals retained after verification were eligible. The restricted guest re-ran the source function on all published examples, then on changed inputs. Reference reproduction failed for 28, one source was unsupported and one produced too few probes. On the remaining 64 tasks, 851 extra reference calls were available. Of the 41 corrective passes there, just **33** also passed all new checks. Outside sorting that fell to **13 of 21**. Shortest retained 32 of 40 overall and 12 of 20 outside sorting. Inputs can be outside an undocumented domain, and unsupported functions restrict this sample. The initial perturbation script encountered mixed scalar types. All four partitions were rerun with [type-matched substitutions](../../studies/focus_stress_v2.py). No choices were revised.

## Intent and consistency

[Reader training](intent-model.json) · [Frozen choices](intent-freeze.json) · [Full comparisons](scores.json)

The reader ranked API names from the same package given a masked description. The comparison used 249 es-toolkit, 162 Remeda and 107 Underscore entries. Just contributed no eligible descriptions. The new reader used 835 earlier NumPy, SciPy and scikit-learn training descriptions after excluding test names. It learned how early words, word roots and the nearest competing names change the relevance of a match. The frozen text sensor's pretraining exposure is unknown. The coding experiment received no intent signals. These are separate capabilities.

| Reader | Correct first of 518 | Correct in first five | Correct on both versions of 343 changed texts | Correct first on 230 new names |
|---|---:|---:|---:|---:|
| Frozen encoder | 65 | 151 | 26 | 47 |
| Simple paired matching | 95 | **213** | 60 | 65 |
| Previous learned reader | 84 | 197 | 56 | 55 |
| New reader | **105** | 202 | **73** | **69** |

Compared with the previous reader, the new one won 30 full-description decisions and lost 9. Against simple paired matching it won 33 and lost 23. An exploratory exact paired test gives p = 0.0011 and 0.229 respectively under independent task assumptions. Examples within a library are correlated. There is no demonstrated decisive advantage over the stronger simple control. The simple control still has better top-five coverage. Across 181 new names appearing only once across packages, the new reader had 54 first choices right, simple matching 50 and the old reader 43.

The new reader got 110 first sentences right versus 105 complete descriptions. On genuinely changed texts, eight previously correct targets were lost when more context was added. This task measures API identification from descriptions. It leaves multi-intent requests, user priorities, and correct implementation of the request unproven.

## Runtime and integration

[Full batch timings](pool.json) · [Proposal timings](speed.json) · [Reversed examples](order.json) · [Read-only trial](smoke.json)

| 523 anonymous two-example tasks | One worker | Four workers |
|---|---:|---:|
| Cold first batch | 19.42 s | 6.95 s |
| Median of two warm batches | 18.08 s | 5.14 s |

The [worker pool](../../forma/focus_pool.py) loads fixed weights once per worker. It reproduces all 523 frozen decisions, including ranking and estimated confidence. An independent reverse-order replay also reproduced every decision. The warm throughput gain was 3.52× on this machine. These figures exclude intent, guest execution and project scanning. Hardware load and process startup affect timings.

On the first 133 tasks, median time for just proposing candidates fell from 4.23 to 2.26 seconds serially and 1.45 to 0.73 seconds with four workers over three passes. The [faster queue](../../forma/focus_fast.py) reuses type compatibility and computes expression costs before allocating expressions. Tests compared proposals and attempt counts to the reference, including additional synthetic worlds. The earlier full prediction path took 7.25 seconds serially, 4.13 seconds with four workers starting and 2.08 seconds warm.

The [optional CLI](../../forma/focus_trial.py) connects tentative intent, ownership, two-example search, independent checks and a final replay. It withholds ambiguous or protected owners, conflicting request readings and competing surviving top choices. Its extra holds are outside the ranking tables. The confidence number describes the first learned selection before correction. It cannot authorize the returned code. The ferry example located charge, proposed multiplication, passed all three calls and held when the file was protected. There is no project write path.

## Recheck locally

From the Forma directory, with existing research state present, these commands verify the archived evidence. They do not train or promote weights. Study scripts preserve sealed receipts, so timing experiments need a separate clean workspace for new timings.

~~~powershell
python -B -m studies.focus_manifest
python -B -m studies.focus_grade
python -B -m studies.falsify_grade select
python -B -m studies.falsify_grade report
python -B -m studies.focus_audit
python -B -m studies.focus_verify strict
python -B -m studies.focus_verify order
python -B -m studies.focus_verify smoke
python -B -m studies.focus_stress_v2 report
~~~

Weights, inert archives, raw answers and per-call guest checks are local under [state/focus](../../state/focus). The [local manifest](manifest.json) records 136 file digests and the Python environment. Hashes bind the receipts to these files. Separate processes and hashes are procedural controls, not a secured blind evaluation service. Both cohorts are now exposed. The sources are pinned in [the first manifest](../../studies/focus_sources.py) and [the follow-up manifest](../../studies/falsify_sources.py).

## Next decision

A perfect selector inside the second search could recover at most 76 of 523 with the existing candidates, six beyond the corrective selector after verification. The highest-value experiment is to learn new reusable multi-step operations from verified training traces. Measure how often an admissible correct option enters search at fixed wall time and fixed attempts. Test request-conditioned search against shuffled requests to isolate what intent contributes. Require a gain on fresh executable references over shortest-first at equal coverage, including outside repetitive operation families, before committing to longer training.
