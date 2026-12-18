# Can a wrong explanation teach Forma a better one?

[Follow-up · Knowledge transfer and computation](transfer/README.md) tests relevance, changed input roles and the cost of retrieval.

12 December 2026 · [Open architecture checkpoint](../../../../../../README.md) · [Previous question study](../README.md)

**Yes, within a supplied language of integer conditions.** A student can propose a rule, ask questions about it, learn from a counterexample and retain a verified replacement. The clearest gain came from constructing explanations for the current case. We have yet to show that accumulating more of them reliably helps other projects.

## One correction you can check by hand

In case 33 from tqdm, the unknown condition compares the first number with the second, substituting 20 when the second number is zero. The student's explanation passed all 32 questions. It predicted true for (20, 0), because it allowed equality in the zero case. The judge found this counterexample. Given the point and the correct bit, the student generated a replacement equivalent to

    if b is nonzero, a < b
    otherwise, a < 20

The solver found no integer assignment separating this replacement from the target. [Actual expressions and witness](teacher.txt). This is a result about an anonymous mathematical condition. No bug in tqdm was diagnosed or fixed.

## The connected loop

[Plan](plan.md) · [Student and experiments](engine.py) · [Teacher](repair.py) · [Independent check](judge.py)

1. **Notice surprise.** Start with [Checkpoint 08](../../../../../../../checkpoint-08/README.md) rules and complements. Ask eight questions from the previous tree and eight by disagreement. Start constructing alternatives when the model gave an observed answer less than 15% probability or no single archived rule fits all sixteen.
2. **Propose explanations.** Try a supplied set of integer tests. On either side of each test, choose a short expression that best explains the evidence there. Compose both branches into one rule. Remove behavior already present on the probe panel, keep at most 32 proposals and retain the original library.
3. **Imagine and ask.** For the next eight observations, compare competing rules on possible inputs. Use the expected reduction in uncertainty about other answers to select a probe. Imagined predictions never count as observations.
4. **Freeze and challenge.** Refit once on 24 answers. Freeze the candidate before eight separate validation calls. Only a rule matching all 32 can contribute to the forecast. Its prediction gets half the weight, with the remaining half held by the archive posterior. This is a provisional belief.
5. **Judge and correct.** After locking forecasts, give a separate solver the target expression and candidate. An integer witness gets replayed through the interpreter. The learner receives the input and correct bit. Require each replacement to fit every earlier answer and all corrections. Allow up to four corrections. Retain the complete history of failures. Unsupported expressions and timeouts cannot count as proofs.
6. **Commit with scope.** Only proved rules enter the verified dictionary. They remain competing hypotheses on a different task. Keep the prior dictionary immutable, append a separate revision, load the child, then restore and replay the parent.

The teacher has privileged access to the target's mathematics. That is realistic for a formal specification or a supported reference implementation. A passing test suite or a person's preference cannot provide this guarantee. The learner did not invent the grammar, trigger, objective or verifier.

## From 619 development cases to a frozen memory

[Development records](events.json) · [Initial audit](dev-audit.txt) · [Repairs](repairs.txt) · [Verified memory](memory.json)

The trigger fired on 461 conditions. Of 265 provisional successes, 257 had distinct behavior on the probe panel within their arity. The first audit proved 69, refuted 168 and could not translate 20. Targeted feedback repaired 53 of the 168, giving **122 verified entries**. Up to four extra random observations repaired 12. The random branch uses the same replacement search and proof gate, with a different observation source. Solver witnesses can vary across runs. Repeated development audits agreed on the proof totals and differed by one in the unresolved versus refuted categories.

## Fresh test, before access to the teacher

[Protocol](protocol.md) · [Freeze](seal.json) · [Sampling](collect_eval.py) · [Counts](counts.txt) · [Forecasts](forecast.py) · [Prediction hashes](locked.json) · [Scoring](evaluate.py) · [Output](results.txt)

We obtained 88 previously unused conditions across 14 source groups. Fifty came from the Python standard library. The other 38 came from 13 packages. The screen rejected duplicate syntax, matching or complementary outcomes on a separate grid, unsupported targets and severe imbalance. Extracted source was parsed as data. Names, calls and lookups became integer slots, so these are synthetic interventions on real condition structures. Some package families can share upstream code with development. This is a small internal test.

Each method gets 32 answers, then predicts 256 disjoint points per condition. Scores use equal weight per condition. Lower probability loss is better. A perfect grid is not a proof.

| Method | Brier loss | Wrong decisions | Perfect grids / 88 |
|---|---:|---:|---:|
| Original archive | .06904 | 8.31% | 7 |
| Loop without transferred memory | .05287 | 5.59% | 23 |
| Matched number of random development expressions | .05252 | 5.61% | 20 |
| First 69 proofs only | .04906 | 5.12% | 24 |
| All provisional development entries | .05154 | 5.46% | 22 |
| Verified memory and random challenge probes | .05251 | 5.70% | 19 |
| Verified memory, always generate | .04870 | 5.43% | 26 |
| Same observations as full loop, omit local proposal from vote | .06200 | 7.46% | 7 |
| Full loop with verified memory | **.04841** | 5.46% | 23 |

The full loop reduced Brier loss by 29.9% relative to the original archive. It won 66 cases, tied one and lost 21. The paired 95% resampling range for the absolute difference was −.03019 to −.01238 by condition, and −.03250 to −.01171 when averaging sources equally and resampling sources. Results are correlated within packages.

* Holding observations fixed, including the local proposal improved 43 cases and worsened three. The mean difference was −.01359, interval −.01977 to −.00850.
* Transferring the 122 entries versus keeping the local loop alone gave −.00445, interval −.01042 to +.00085. Neither this benefit nor the value of the 53 repaired additions is established. Always searching achieved more perfect grids. The trigger skipped 18 searches. The comparison with random challenge probes was also inconclusive by condition.
* The full run took about .99 seconds versus .29 for the original archive on this machine, excluding setup, training and proofs. This study demonstrates no speed advantage.

## After sealing the answers

[Teaching code](teach.py) · [Results](teacher.txt) · [Audit](audit_loop.py) · [Replay output](audit.txt) · [Child revision](test-delta.json)

Of 88 cases, 18 skipped search, 12 failed the first 24 checks, 12 more failed validation and 46 passed all sampled checks. Of those 46 the judge proved 12, refuted 33 and could not translate one. Counterexamples led to **15 verified repairs out of 33**, versus three with random observations. All three random successes were also targeted successes. After correction, 27 cases had proofs, 16 remained refuted and three were unsupported. No test correction changed the preceding forecast scores.

All 27 additions differed from previous entries on the probe panel. Loading them and restoring the parent preserved all 88 original paths, candidates and acceptance decisions. The new revision is stored separately so these used evaluation cases cannot silently enter the old benchmark.

## Architecture decision

Keep experiments, provisional rules, proofs, counterexamples and their dependencies together. Require a scope for every claim. Spend the next research effort on **when to reuse an explanation**. Test retrieval based on predicted relevance to a new problem against inserting every proof, leaving memory unchanged and a matched set of unrelated rules. Require gains on new project families after charging retrieval and proof costs. Keep intent, taste and project-scale reasoning open.

## Reproduction

In this directory on Windows, use Python 3 with NumPy, psutil, threadpoolctl, z3-solver and the linked previous checkpoint files. Run python -B evaluate.py and python -B audit_loop.py against the saved records. For regeneration use a copy and run engine.py, judge.py, repair.py, forecast.py --seal, collect_eval.py, forecast.py, evaluate.py, teach.py and audit_loop.py in that order. Package versions affect extraction. Solver versions can affect witnesses. The seal checks the named files and the saved forecast hashes. It is an internal reproducibility check, not external administration.
