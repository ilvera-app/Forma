# Learning which evidence to inspect

[Follow-up · Can Forma construct useful questions before it knows the goal?](questions/README.md) Tests whether the value of an answer extends to other predictions.

12 December 2026 · [Parent study](../README.md) · [Open architecture checkpoint](../../../../README.md)

**Finding.** Training a student to predict how much of a read might be wasted worked better here than training it to predict the absolute number of wasted labels. The student can guide a search without getting authority to declare that the answer is known. This saved label reads. It did not demonstrate faster execution.

## What was learned

Each case mixes two histories of 32 calls. We know the counts of the joint edit outcomes. We hide which calls came from which source. A query reveals the split for one pattern at a cost of all its source labels. The eight questions ask whether each edit changes or rejects at most t calls in each source. Calls and edits follow the [earlier simulator](../../README.md).

The verifier considers **all** assignments consistent with the two source sizes and the evidence read so far. No learned family rules remove possibilities. If T calls were affected overall and x in the first source, passing requires T − t ≤ x ≤ t. The possible x form an integer interval. The verifier stops once every feasible assignment agrees for each question. We checked every returned decision against the hidden counts. [Independent enumeration](verify.py) also checked 384 small read states against exhaustive assignment and query search. [Output](check.txt)

During development a teacher knows the actual split. For every subset S of inspected patterns it computes C(S), the minimum total label cost of any sufficient superset. This is a hindsight lower bound. It takes exponential work in the number of patterns and runs outside the deployed policy. For a query j costing nⱼ labels the two learning targets are

    absolute penalty = C(S ∪ {j}) − C(S)
    fractional penalty = absolute penalty / nⱼ

The student ranks candidates by lowest predicted penalty using boosted regression trees. It sees counts already revealed, prices, remaining uncertainty and supplied features describing how queries relate to unresolved questions. It sees neither the hidden allocation nor the teacher's costs at evaluation. Penalties for different candidates can all be zero when several cheapest certificates exist. The predictor is a heuristic, with no guarantee of optimal order.

## First test and failure

[Protocol](plan.md) · [Core](core.py) · [Fit](fit.py) · [Frozen hashes](frozen.txt) · [Generator](generate.py) · [Evaluation](run.py) · [Output](results.txt)

At t = 16 on 600 new pairs the previous unrestricted strategy used 15,168 reads. The first student used 14,307. A stronger rule that favors evidence on the smaller side of several questions, weighted by inverse side size, used 13,831. The student's paired 95% resampling interval was 0.34 to 1.24 extra labels per pair against this rule. Increasing training from 32 to 256 to 1,338 pairs gave 15,600, 14,361 and 14,307 reads. The hindsight bound was 11,267.

## Follow-up with a new draw

[Follow-up plan](second.md) · [Revised student](second.py) · [Model hashes](second-frozen.txt) · [Generator](generate_new.py) · [Output](second-results.txt)

Two changes were tested separately. First, normalize the target by price. Second, group unread patterns that agree on all currently unresolved questions. One entire group can be left unread if everything else is inspected, since the total source sizes fix the group's split. We added features about the cost of disturbing the largest such group. The stronger hand-written rival penalizes queries that reduce the maximum mass that can be skipped.

| Reads for 600 pairs | t = 8 | t = 16 | t = 24 | Changed questions at 16 |
|---|---:|---:|---:|---:|
| Smaller side weighted by size | 3,912 | 14,006 | 18,125 | 15,073 |
| Protect largest group | 3,912 | 13,815 | 17,950 | 15,056 |
| Original learner | 3,652 | 14,515 | 19,019 | 15,752 |
| Group features only | 3,629 | 14,096 | 18,707 | 15,514 |
| Fractional target only | 3,674 | 13,072 | 17,363 | 14,378 |
| Both | 3,644 | **12,995** | 17,141 | 14,357 |

At the primary threshold the revised learner saved 820 labels, 5.94% relative to the strongest hand-written rival. Paired 95% resampling over 600 pairs gave 1.07 to 1.67 labels saved per pair. All 4,800 decisions matched full replay. The combined learner took 0.429 seconds versus 0.320 for the smaller-side rule and 0.496 for the protected-group rule. The fractional learner alone took 0.317 seconds. These are single batched CPU measurements, including common feature computation, excluding training, data generation and any real retrieval latency. No speed win established.

The changed questions ask whether exactly one of two neighboring edits affected the call. Each test draw has 600 distinct histogram pairs. The two draws varied keyword-only argument counts, which rarely affect the simulated edit outcomes. They share the same generator, eight edits, call styles and supplied source sizes. These are fresh draws within one controlled task. No independent project qualification or autonomous invention of the learning rule is claimed.

## A decision worth examining

[Audit](audit.py) · [Traces](audit.txt). Against the protected-group rule the revised learner won 263 cases, tied 272 and lost 65. In case 151 it chose a costly group of 17 first. All 17 belonged to the same source. One further label settled everything. That matched the hindsight minimum of 18 versus 40 for the rule. In case 161 it spent 30 versus the rule's optimal 17. On the earlier archived pairs, a retrospective check at 16 gave 21,343 reads versus 22,226 for the rule.

**Architecture decision to discuss.** Keep attention advisory and the evidence test independent. The fractional target alone captured most of the savings. Next test this division on another decision where the cost is actual project retrieval or execution. Charge computation and I/O, compare against direct replay, and measure incorrect commitments separately. Here the teacher, features, actions, proof and questions were supplied.

To reproduce from this directory on the same Windows Python environment, use generate.py, fit.py, run.py, generate_new.py, second.py --fit, second.py, verify.py and audit.py with python -B. The saved frozen.txt records fit.py output including model hashes. Regenerating models can change hashes across library versions. Keep original artifacts for comparison. Only load trusted local pickle files.
