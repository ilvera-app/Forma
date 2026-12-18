# Which question will make other predictions better?

[Follow-up · Learning from counterexamples](loop/README.md) connects the question tree with explanation generation, independent verification and reversible memory.

12 December 2026 · [Attention](../README.md) · [Open checkpoint](../../../../../README.md)

**Candidate for Forma.** An internal question can be a possible experiment, the set of explanations it separates, and its expected effect on other beliefs. A useful answer may matter to many goals. Keep the question, observations and competing explanations available. A short sequence of answers is a lossy view of a concept.

## Before the learner saw the evaluation tasks

[Plan](plan.md) · [Construction](design.py) · [Frozen trees](trees.json) · [Hashes and timing](frozen.txt)

We used 1,953 archived integer conditions from [Checkpoint 08](../../../../../../checkpoint-08/README.md) with two to five anonymous slots. For each slot count we built a tree of questions. An answer is one bit from running an input through an unknown condition. The next question depends on earlier answers. Each leaf holds an implicit distribution over archive rules and their complements. A match multiplies the weight by .94 and a mismatch by .06 before normalization.

We supplied a generator that copies, negates, zeroes or offsets one input at a time, sometimes twice. The learner searches 384 ordinary inputs and 384 mutations. It scores each candidate by how much observing its answer would reduce uncertainty about the answers on 48 other inputs to the archived rules. With current weighted rule predictions H for the candidate and Y for this panel, the ranking is proportional to

    sum_j Cov(H, Y_j)^2 / (q (1 − q)), where q = .06 + .88 E[H].

This follows by conditioning the panel mean on the two possible noisy answers and measuring the variance of that mean. We supply the objective. The learner chooses the questions and their order. It has no access to the eventual test programs, requested changes or test answers during tree building. At evaluation all strategies use the same posterior update and eight observations. The program chooses paths in a precomputed tree. It does not invent an unrestricted experiment language.

## Evaluation

[First scan](sample.py) · [Extended scan](extend.py) · [Counts](extended.txt) · [Scoring](score.py) · [Results](results.txt)

We parsed local Python package code as data. Names, calls and lookups become independent integer slots, so these are controlled branch experiments. No extracted package code runs. Before scoring, we expanded the first 150-file scan from 199 to 619 conditions across 23 packages. We removed archived syntax and matching or complementary behavior on a separate 512-point screen. Each task uses 256 new pairs differing at one slot. All scoring inputs are disjoint from the initial question pools and screen. The second goal asks whether changing a slot flips the result. It uses each archived rule's paired predictions, preserving their dependence.

| Policy | Brier loss after 4 | After 8 | Flip loss after 8 | Wrong decisions after 8 |
|---|---:|---:|---:|---:|
| Eight random inputs | .15508 | .12387 | .10665 | 17.56% |
| Disagreement among 128 | .14642 | .10045 | .09305 | 12.75% |
| Disagreement on same 768 | .14497 | .09440 | .08581 | 12.08% |
| Transfer on 768 ordinary inputs | .12059 | .08490 | .08308 | 10.98% |
| Transfer with mutations | .12321 | .07995 | .07713 | 10.00% |

Lower is better. Packages receive equal weight. The primary loss improved by 15.3% over matched disagreement, winning in 20 of 23 packages. The paired 95% resampling range for the absolute difference was −.02613 to −.00407. Against ordinary transfer the range was −.01238 to +.00089. The advantage of mutation alone is uncertain. Small packages have disproportionate influence. Giving every condition equal weight gave .09495 versus .11338 for matched disagreement. All four transfer trees took about 1.16 seconds to construct on this run versus .09 seconds for matched disagreement, excluding data preparation and scoring. No end-to-end speed claim.

## What did a generated question discover?

[Contrast check](contrast.py) · [Output](contrast.txt) · [Path audit](audit.txt)

For a four-slot condition, the generator changed (0, 1, −32, 1) to (0, 0, −32, 0). That question appeared seventh for case 60. Consider two archived hypotheses, with integers interpreted as true when nonzero.

    A = (a or b or c) and not d
    B = not ((not a and (not b or c == 1)) or d)

They agreed on all 768 ordinary candidates. A returns true and B false on the generated input. We found two such collision groups at four slots and none at the other arities. Across the four trees, visited mutations produced 121 distinct partitions absent from the ordinary candidates, counting a partition and its reverse once per arity. Most new partitions recombine distinctions that several ordinary tests could already make.

Eight answers are still a weak identity. Cases 515 and 73 took the same path. One tests the parity of three inputs and the other tests whether the first is nonzero and the remaining sum exceeds three. They disagreed on 138 of 256 later inputs. The measured probabilities are forecasts, never proofs.

## Five follow-up runs

[Replication](repeat.py) · [Results](repeat.txt)

We changed candidate and panel seeds, reused the 619 tasks, and added a disagreement policy forced to start with the transfer policy's first question. Forecasting uses the same sampling procedure, regenerating disjoint scoring pairs for each new candidate pool. The original task screen remains fixed. These reruns are sensitivity checks, not five independent benchmarks. We averaged repetitions before resampling packages.

Mean eight-question Brier loss was .07918 for transfer with mutations, .07906 for transfer with ordinary inputs, .09940 for disagreement with the same first question, .10272 for matched disagreement and .11714 for random inputs. Transfer with mutations beat both disagreement controls in every run. Against matched disagreement the relative reduction averaged 22.9%. Against ordinary transfer the mean difference was +.00013 with a paired range from −.00169 to +.00194. The corresponding change-prediction losses were .08095 versus .08051. We have evidence for asking questions with reusable answers. We lack evidence that the mutation grammar improved average performance. [Checkpoint 08](../../../../../../checkpoint-08/README.md) found a weaker result using a different prior and protocol. This study changed several things together, so we cannot attribute that difference to any single change.

## Recommendation

Keep the mechanism for estimating which question informs several beliefs. Next, ask whether an unresolved disagreement should trigger a new candidate explanation as well as a new experiment. Use repeated failures on old predictions to propose an explanation, freeze it, and require it to predict consequential observations on different projects. Preserve the old view until the new one earns its cost. The decision to value broad predictive accuracy remains human-supplied. Neither autonomous intent nor general curiosity has been demonstrated.

Run score.py, audit.py, contrast.py and repeat.py with python -B in this directory using the saved cases and trees. NumPy, psutil, threadpoolctl and the Checkpoint 08 files are required. design.py rebuilds the trees and prints the hashes recorded in frozen.txt. sample.py then extend.py rescan local packages and may change the benchmark on other installations. Scoring initially stopped during partition reporting because floating-point bits needed conversion to integers. The corrected report uses unsigned bytes. No trees or predictions were tuned to that correction.
