# Checkpoint 09 · Can Forma construct a missing explanation?

12 December 2026 · [Qualification plan](plan.md) · [Methods](method.md) · [Previous checkpoint](../checkpoint-08/README.md)

**Yes, in a restricted sense.** The student built Boolean expressions from observations. On 24 of 418 previously reserved conditions, its highest-ranked expression in each of two runs was proved equivalent to the target over all integer inputs. For **10 of those 24**, no single candidate from the previous library, the enlarged fixed search or the blind search even matched the finite scoring grid. The student discovered useful combinations inside a language we supplied. We have no evidence here of a new mathematical primitive or a general software engineer.

## One example worth examining

At [a condition from synphot](https://github.com/spacetelescope/synphot_refactor/blob/9c064f3cff0c41dd8acadc0f67c6350931275b9f/synphot/spectrum.py#L1333-L1448), the learner saw only four integer slots and the answers to 32 questions. Let A, B, C and D mean the corresponding slots are nonzero. The benchmark's hidden condition was

    ((A AND B) OR NOT C) AND D

On the first pool the learner formed two partial results, NOT D and (NOT (A AND B) AND C). It learned to return true only when both partial results were false. On the second pool it formed D AND NOT C and D AND A AND B. It learned to accept either. These are different expressions for the same condition. Both passed the solver check. We gave the learner the ability to fill in a truth table. It inferred the entries for these particular intermediates. NOR and OR are familiar operations.

This example is the only one of the 24 repeatably proved conditions where a learned table appeared in the winning expression. The simpler chain search already reached 23. Most of the exact results came from composing checks using existing operators.

## Qualification results

The 504 previously reserved owner names yielded 418 eligible conditions from 213 repositories under 195 owners. Of 2,142 reserved templates, 687 failed scope or name filters, 562 had extreme outcomes, and 475 duplicated earlier or reserved screening behavior up to complement. The two question pools and score inputs are new. No answer passed between tasks. We saved forecasts before generating scoring outcomes. The two runs use different questions and the same 512 scoring rows per condition, for 214,016 distinct condition and input cases. These are anonymous integer abstractions of real Python conditions. The test does not execute the surrounding programs.

| Method at 32 questions | Brier error ↓ | Accuracy | Perfect votes twice / 418 | Top rule proved twice | Mean ms per run |
|---|---:|---:|---:|---:|---:|
| Previous library | .09203 | 89.09% | 5 | Unmeasured | 1.7 |
| Larger fixed library | .06156 | 92.85% | 32 | 20 | 36.0 |
| Blind composition | .06453 | 92.42% | 22 | 14 | 40.6 |
| Error-guided chains | .05899 | 93.32% | 34 | 23 | 18.1 |
| Chains plus learned truth tables | **.05403** | **93.86%** | **35** | **24** | 47.1 |

Brier error is the average squared difference between predicted probability and actual outcome. We average runs within tasks, tasks within owners and owners equally. Perfect votes count tasks with all 512 binary decisions right in both runs. The proof column refers to a separate, single highest-ranked expression. Timings are local elapsed time including prediction and candidate selection. Both expanded controls were faster on the final set despite slower development timings. Answer budgets match. Compute costs differ. The guided chain method is the most attractive speed candidate, with roughly 38% of the fusion method's time and 23 repeatable proofs against 24.

### How much did the new method add?

- Against the old method, adding guided composition and tables reduced probability error by **41.3%**. It gained 30 repeatably perfect tasks without losing any of the five old ones.
- Against the large fixed search it reduced probability error by **12.2%**. The absolute reduction was .00753, with a paired owner resampling range of .00372–.01148. It won at 126 owners and lost at 65. It gained 12 perfect tasks and lost 9, so the net gain of three in exactness is modest.
- Against guided chains alone the error reduction was .00495, range .00245–.00759. Giving the chain reader the very same questions and answers as fusion still left a .00355 gap, range .00219–.00517. The way the answers were combined contributed to the gain.
- On the 188 more balanced conditions, fusion scored .06448 against .08079 for large fixed and .07208 for guided. The owner-level difference ranges again favored fusion. These are 5,000 paired owner resamples at the 2.5th and 97.5th percentiles. They do not address every source of uncertainty or provide an independent replication.
- At 16 probes, fusion had 17 repeatably perfect conditions versus 19 for large fixed. The remaining probes brought fusion to 35, gaining 18 and losing none. The previous checkpoint's near-flat exact count did not persist after changing the learner.

## Why verification matters

Across 836 fusion runs, 120 individual top rules matched all 512 scoring rows. An additional solver audit proved 92 and refuted 28. On condition 4427, both runs learned that the second input must equal zero. The actual condition also required the first input to be at most 25. Input (26, 0) refuted the learned rule. High confidence poses the same issue. At a 95% confidence cutoff, the fusion vote answered 92.9% of individual predictions and missed 4.35% of those answers.

The audit translated sampled-perfect formulas and the hidden normalized condition into Z3 integer constraints and asked whether any inputs could make their Boolean results differ. An unsatisfiable result establishes equivalence under that encoding. Returned counterexamples were independently replayed. No candidate sent for this check was unsupported or timed out. The checker used privileged access to the target after forecasts were sealed. These are external checks, not a demonstrated ability for Forma to prove correctness from examples alone. The result does not cover the original Python types, calls, side effects or reachable states.

A further comparison checked all supplied individual candidates, including complements and all four rounds of blind proposals. Single library members could match the scoring grid for 13 tasks in the old library, 86 in large fixed and 92 in blind. Of the 24 repeatable fusion proofs, 23 lay outside the previous library, 11 outside large fixed and 10 outside all three. This does not exclude other possible enumerations or a vote of several members.

## Architecture recommendation

Keep the original observation, candidate expression, scope and verification result separately. Use the cheap chain search first. Treat escalation to a learned table as an experiment to test under a time budget. Preserve earlier candidates and ask for evidence that distinguishes them before accepting a final expression. An unresolved limitation is operation choice. A target involving a remainder modulo three defeated the learner. Our grammar did not contain a remainder operator.

**Next experiment proposed.** Can Forma learn when its current language is inadequate, then acquire and reuse a missing operation across unrelated tasks? Separate discovery from reuse. Compare against a stronger fixed library, chains and a cost-matched search given the same raw actions. Save the 418 used reserve tasks as development evidence only. A new source or fresh independent owners are needed before another qualification claim.

## Audit trail

[Scoring log](scores.txt) · [Forecast integrity](seal.json) · [Frozen source hashes](freeze.json) · [Raw transcripts](records.jsonl) · [Per-task scores](metrics.jsonl) · [Program audit](audit.txt) · [Proof results](proofs.txt) · [Proof and counterexample records](certification.json) · [Candidate coverage](novelty.txt)

The scalar oracle reproduced all 214,016 outcomes. The audit parsed 8,360 recorded expressions and replayed 47 sampled policies. Its first replay passed raw integer truth values where the learner expected Boolean labels. Converting to Boolean as in the actual evaluator fixed the audit. No frozen predictor or answer changed. The coverage audit groups all task IDs sharing a scoring signature.

[Model](model.py) · [Harness](harness.py) · [Scorer](qualify.py) · [Audit](audit.py) · [Symbolic check](verify.py) · [Novelty check](novelty.py)

To verify the saved run in this folder, use Python 3 with NumPy, psutil and z3-solver. Run python -B qualify.py, python -B audit.py, python -B verify.py and python -B novelty.py. These scripts require the previous checkpoint files and project layout. To regenerate, use a separate workspace preserving the checkpoint-09 directory name and prior data. Copy the source files and plan there without the generated freeze.json. Run python -B harness.py before scoring. Timings and corresponding record hashes vary. The qualification run took about 129 seconds before scoring.
