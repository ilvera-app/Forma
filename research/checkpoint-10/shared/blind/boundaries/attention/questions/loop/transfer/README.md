# Reusing a relation when the arguments change places

[Follow-up · Learning input roles](roles/README.md) tests limited search and active challenges against full enumeration.

12 December 2026 · [Parent loop](../README.md) · [Open architecture checkpoint](../../../../../../../README.md)

**Recommendation.** Keep the original proof attached to its original claim. For a different problem, let Forma try different assignments of the old rule's input roles and rank them against observations. Use the best matches as hypotheses. They still need a new check. The small dictionary of verified explanations did not reliably improve forecasts. Searching the wider archive did.

## The measured tradeoff

[Runnable comparison](integrated.py) · [Timing and examples](integrated.txt) · [Held-out results](test.txt)

| Same starting archive and 32 observations | Warm ms per condition | Owner-averaged probability loss | Wrong decisions |
|---|---:|---:|---:|
| Original loop | 9.97 | .03802 | 5.87% |
| Exact computation improvements | 5.87 | .03802 | 5.87% |
| Optimized loop plus wider retrieval | 7.83 | .02606 | 4.10% |

The combined version reduced probability loss by 31.5% and warm runtime by 21.4% versus the original here. Its extra search cost 1.96 ms per case over the fastest version. Cold setup for all four arities took 3.58 seconds, including the archive and fixed prediction panels. Timings are six alternating CPU runs over 38 tasks, one numeric thread, after warmup. Each includes the 32 abstract observations and the forecast on 256 points. Proof checking runs separately. These are development measurements on one machine, with small integer programs and precomputed grids.

## What was transferred

The first 16 observations are identical across comparisons. For a rule of d inputs, try all d! assignments of its slots. Rank candidates by how many of the 16 answers they explain, also allowing their complements. Prefer shorter expressions on ties, then a seeded order. Skip behavior already represented among the selected items or their inverses. Append at most 16 rules and their inverses to the original search for the remaining probes. Nothing in retrieval reads the scoring labels. Matching can change the next experiments as well as which local explanations the student builds.

In [case 26](integrated.txt) the new condition is equivalent to b − a > 10c. Among the first three retrieved rules was b − a > 5c. It captured a related comparison. The error fell from .10022 to .01518, even though the local proposal failed its checks. Several hypotheses and probe choices changed, so the result cannot be attributed to this one rule. In case 9 the error rose from .27752 to .32491.

## Comparison and uncertainty

[Initial plan](plan.md) · [Validation](validation.txt) · [Follow-up fixed before test](followup.md) · [Hashes](freeze.txt) · [Evaluation](compare.py)

The primary hypothesis concerned the 122 verified explanations learned in the previous experiment. The wider archive was a secondary comparison chosen after validation. It contains the earlier 1,953 conditions at arities two through five. Every method already has these conditions in their original order.

| Additional retrieval | Validation, 36 owners | Test, 24 owners | Retrospective, 23 packages |
|---|---:|---:|---:|
| None | .05878 | .03802 | .04250 |
| All verified, original slots | .06161 | .03816 | .04222 |
| Verified, best role matches | .05026 | .03960 | .04066 |
| Same-size random development library, best role matches | .04288 | .03766 | .03970 |
| Wider archive, retrieve without rearranging | — | .03901 | .04250 |
| Wider archive, random rearranged rules | — | .03783 | .04322 |
| Wider archive, best role matches | .03706 | .02606 | .03211 |

Lower is better. Average squared probability errors within each owner then weight owners equally. The small verified arm lost .00158 against no retrieval on test, with a paired 95% resampling range of −.00208 to +.00547. The wide arm won on 16 of 24 test owners, with mean difference −.01197 and interval −.02114 to −.00441. It also beat random rearrangements and the same archive with unchanged input order. Giving every condition equal weight instead yielded .03703 versus .04891, a 24.3% reduction. The held-out sample is small and the intervals are exploratory.

[Retrospective results](cross.txt) cover 619 conditions from the earlier study. For each task the verified bank and random development control exclude entries from that task's source package. The wider archive comes from a separate corpus. Wide matching improved package-average loss by 24.5%, winning on 21 of 23 packages. We previously used this sample for development, so it is supporting evidence only.

[Coverage audit](build.txt) found an exact or complementary grid match among permutations for 8 of 38 test conditions. All eight were retrieved. Among the other 30 conditions across 21 owners, the mean difference was −.01298 with interval −.02367 to −.00435. On the larger retrospective subset without exact matches the interval crossed zero. This grouping uses scoring answers after prediction. Perfect agreement here is finite-sample behavior.

**Proof limits.** The wide method still had only six perfect prediction grids, tied with the no-retrieval loop. Of its 21 provisional test rules, the solver proved one, refuted 19 and could not translate one. With no retrieval, one was proved, 16 refuted and one unsupported. The corresponding audits took .085 and .083 seconds across the test set. No test proposals entered the verified dictionary. Better probabilities alone cannot justify a code change.

## Computational changes

1. [Profile](profile.txt) and [optimized loop](fast.py). Maintain mismatch counts incrementally, reuse weights and arrays, pack truth tables for deduplication and avoid repeatedly stacking the same candidates. [Five alternating runs](speed.txt) over 192 cases reduced median time from 2.119 to 1.198 seconds, **1.77× faster**, with identical episode records and byte-identical forecasts. This comparison uses the previous loop's full verified memory, a different starting configuration from the integrated timing above.
2. [Reference retrieval](retrieve.py) and [compact retrieval](compact.py). Use packed signatures, partial ranking and a reusable per-arity scratch buffer. The wide index's NumPy arrays fell from 288,497,116 to 10,301,916 bytes. The two validation runs produced matching traces and prediction files. These sizes exclude expression objects, keys, working arrays, and the original model. Scratch space across all four arities is approximately 61 MB. [Compact timing](validation-compact.txt) includes attaching selected records.
3. [Index construction](build.py). Evaluate aligned inputs in batches with conservative integer magnitude bounds. Fall back to the original object interpreter for unsupported operations and potential overflow. The packed tables, item ordering and prediction panels matched the reference for all 43,468 variants. The comparison took 2.31 versus 10.91 seconds for wide index construction. It also checked the selected records and forecasts on all 104 validation and test conditions.

The implementation is a serial research prototype. Workspace reuse and the temporary kernel replacement during construction assume one caller. The bounded evaluator is specific to the measured integer grids. Do not extrapolate its safety or speed to arbitrary source code. Exhaustive permutations scale factorially. The next high-value test is to infer a small set of possible input-role assignments from observed effects and compare it with exhaustive matching on larger arities, including cold cost, proof yield and failure rates.

## Data and reproduction

[Sampler](sample.py) and [reader](source.mjs) use the [pinned CodeSearchNet Python validation and test partitions](https://huggingface.co/datasets/code-search-net/code_search_net/tree/bd0cf261e357a3eb5c8fba490d23ec1a1cd59555/python). The reader verifies both file hashes. We excluded archive training owners, validation owners from the test split, duplicate templates and matching or complementary outcomes on a separate screen against earlier material. [Counts](counts.txt) show 66 validation and 38 test conditions. We only parse code as data. Anonymous integers replace program values, so these conditions need not represent reachable executions. Owner separation concerns this archive and cannot exclude every upstream dependency.

Run python -B integrated.py from this directory for the combined comparison, or python -B speed.py for unchanged-output profiling. With the parent environment and saved cases, experiment.py validation runs the reference. compare.py validation test cross runs the packed study, then build.py audits coverage and construction. The final compare.py adds two controls beyond the seven-method validation files. Run it in a copy to preserve the original frozen results. Regenerating source cases requires Node, the Checkpoint 08 parquet reader, curl and network access. No external download is needed for the saved evaluation.
