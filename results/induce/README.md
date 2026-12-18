# One learner for mixed programming tasks

15 December 2026 · [Protocol](../../studies/INDUCE.md) · [Generated Python](subset_xor.py) · [Decision](../../PLAN.md#current-decision-after-mixed-induction) · [Audit](audit.json)

**One compelling algorithm emerged. General coding reliability is still poor.** The same learner searched across every task without being told which domain it belonged to. It passed 126 of 817 public-example tests, up from 98 with learning removed. On the much stronger repeated-call test, active learning from up to six extra observations passed only 6 of 174 across all checks. Keep this trial separate from the active agent.

## A discovery we can explain

Forma received two anonymous input–output observations for a task later identified as [Sum of All Subset XOR Totals](https://leetcode.com/problems/sum-of-all-subset-xor-totals/). It did not receive the prompt, test identifier, reference code or an operation for this problem. The [exact emitted function](subset_xor.py) has size and type guards. Its computational core is shown below.

~~~python
result = 0
for event in values:
    result = result | event
return result * (2 ** (len(values) - 1))
~~~

It computes the sum over all subsets by folding the list once. With fixed-width bounded inputs this takes linear work. Brute force visits an exponential number of subsets.

### How it happened

1. The memory supplied a previously induced fragment for length minus one. The complete program did not occur among the recorded teacher solutions.
2. On the original two examples the [search trace](ablation.json) first admitted that fragment at proposal 33, the bitwise-OR loop at 335 and the power expression at 1,370. At 3,703 the inverse search found that multiplying the two effects satisfied both equations.
3. The correct program ranked seventh of ten. Forma's first choice was wrong. Its first additional observation refuted that choice and reduced the surviving set to two. With three observations the formula ranked first. The active loop used six extra observations in total. Starting a new search on all eight at once found zero candidates. Retaining earlier hypotheses mattered.
4. Removing memory while keeping the same search budget prevented this formula from appearing in the retained candidates on two or three observations. Keeping memory and removing learned operation priorities recovered it. This ablation isolates a contribution from retrieval in this case. It does not show that learning is necessary for every possible solver.

The [post-selection check](witness.json) re-created the active decision from frozen weights, compared the generated function with explicit subset enumeration in the restricted Python guest and found **2,362 out of 2,362 new inputs correct**, covering 790,596 subsets. This included all 1,356 previously unseen lists of length one through five with elements from one through four, plus distinct randomized and boundary cases through length 12. The check excluded the original examples and both later evidence pools. This was an investigation of a selected success, outside the aggregate benchmark. Some of the earlier automated perturbations included zero and negative values outside the published problem constraints. The brute-force audit stayed within the stated positive domain.

### Why it works

Consider any bit. If no input has the bit, no subset XOR has it. Otherwise fix one element that has the bit. Pair each subset with the subset obtained by toggling membership of that element. Exactly one of each pair has the bit set in its XOR. There are 2^(n−1) such pairs. Summing the contributions of all bits gives the bitwise OR of the inputs multiplied by 2^(n−1), for nonempty lists of nonnegative integers. This explanation was derived after the run. The learner did not generate the proof.

## What was connected

The prior string prototype had a dedicated operation sequence representation. It did not exercise much of the earlier typed algebra. The [mixed engine](../../forma/unified.py) now uses one path for all supported examples. The human-supplied mechanisms and learned components have different roles.

| Component | Role in this experiment |
|---|---|
| [Typed terms](../../forma/concepts.py), [folds](../../forma/fold.py) and [printing](../../forma/python_edge.py) | Existing operators, typed values, lazy branches, bounded map/filter and state updates. These are supplied primitives. |
| [Shared search](../../forma/unified_search.py) | Pools effects across observations. Tracks partial matches under Boolean masks. Looks up complementary effects for addition, subtraction and multiplication. Binds ordinary operations to items and running state. |
| [Mathematical representation](../../forma/meaning.py) and [memory](../../forma/unified_memory.py) | Uses distribution summaries, input–output associations, role comparisons, a regularized multivariate regression over operator usage and nearest-neighbor retrieval with new role bindings. |
| [Selector](../../forma/unified_rank.py) | One global model learns which matching programs survive later calls using complexity, reuse, predicted operations and simulated perturbations. |
| [Inquiry](../../forma/unified_inquiry.py) | Splits candidate predictions by disagreement, requests a bounded number of observations and reopens search after contradictions. |
| [Reflection](../../forma/unified_reflect.py) | An exploratory later pass considers exact rational affine relationships, recursive conditional partitions and local substitutions over the same terms. |
| [Translation and disagreement](../../forma/unified_boundary.py) | Checks eligible printed Python against a second representation and searches for inputs on which competing programs disagree. |

This does not connect every prior research component. The earlier graph runtime, full latent state induction, long-term identity, project-wide reasoning and taste mechanisms were not trained or scored here. The mixed benchmark did not use natural-language intent. No neural controller designed its own primitives or its own learning algorithm.

## Shared teacher and separation

The previous 414 fit tasks and two already opened mixed studies with 523 and 133 tasks formed the input pool. After filtering, truncating to eight examples by digest and collapsing duplicates, 1,047 tasks supplied 4,929 observations. No curriculum or specialist was keyed by task label. The teacher used four CPU workers and completed its search pass in 78.6 seconds.

* 430 tasks had at least one candidate matching the classroom observations. These observations can underdetermine the true function.
* 422 supplied reusable expressions. The bank contains 1,258 entries with repetition, 714 distinct expressions including subtrees and 336 distinct first programs. The first programs include 72 conditional nodes, seven maps, four filters and three accumulations.
* Four folds excluded each lesson from the memory bank and fitted projection used to teach that lesson. The [selector](selector.json) saw 25,664 candidate outcomes from 655 situations, of which 271 contained both successful and failing alternatives. Little discrimination is possible when all options fail together.

[Training receipt](teacher.json) · [Memory receipt](memory.json) · [Split receipt](external.json) · [Frozen choices](primary-freeze.json)

## Fresh published examples

The source archives were [CodingBat Python exercises](https://github.com/bliiir/codingbat/tree/6997832a034a524a5edcec061f2db6e7705d8ec2) and a [public LeetCode example collection](https://github.com/neenza/leetcode-problems/tree/16c26d1bcfdc17a0290f7083e86c4e9387b2e248). Sources were read as inert data. The extractor used direct literal examples for one to four positional arguments and strict scalar or flat collection values. Unsupported inputs include nested data structures and many tasks requiring objects or mutable interfaces. Of 68 parsed practice subjects and 2,913 challenge records, 817 supplied at least three eligible examples and 976 supplied exactly two. This is a local example test, not a submission to either official judge.

Every run on the 817-task cohort saw exactly two observations before choosing. Scoring required all published calls including the visible ones. Exact training pairs were removed. The disjoint subset also excludes shared input arguments regardless of output. Cases with no program earned no pass. Domain slices were assigned only for reporting and overlap.

| Cases | Count | Prior engine | Shared search without learning | Learned search, shortest | Learned search and ranking |
|---|---:|---:|---:|---:|---:|
| All | 817 | 84 | 98 | 106 | **126** |
| No training input in common | 579 | 61 | 76 | 75 | **100** |
| No string values | 515 | 47 | 55 | 67 | **82** |
| Collections present | 492 | 44 | 49 | 60 | **72** |
| Boolean values present | 107 | 37 | 31 | 35 | **43** |
| Numeric scalars only | 52 | 3 | 5 | 5 | **5** |
| Text present | 302 | 37 | 43 | 39 | **44** |
| CodingBat | 56 | 7 | 9 | 10 | **15** |
| LeetCode | 761 | 77 | 89 | 96 | **111** |

All three new methods had a cap of 4,000 proposals per task. The previous engine used its original 420. The prior-engine improvement includes a change in compute and architecture. The matched-cap comparison won 61 and lost 33 versus no learning, and won 51 and lost 31 versus shortest after learned search. These are paired descriptive results on related tasks. Learned search used 3,093,685 proposals, versus 3,100,494 without learning. The selector also used 295,437 counterfactual evaluations. Costs vary by expression. The four-worker comparison took 127.6 seconds, excluding grading.

The student made **640 offers, of which 514 were wrong**. The previous engine offered 348 with 264 wrong. Pass counts alone obscure this problem. Among 126 passes, 121 contained nested operations, 61 contained an archived composite fragment inside a new expression, 66 used arithmetic, eight used loop constructs and five used explicit conditionals. Fragment occurrence alone cannot establish causal reuse.

On the one-example diagnostic the student solved 96 of 976 against 100 without learning and 88 previously. More compute did not make one observation adequate. [Primary results](primary-scores.json) · [Diagnostic](single-scores.json)

## Why most apparent wins disappeared

For stronger checks, the reference owner independently extracted implementations from four CodingBat solution collections by [michael-bateman](https://github.com/michael-bateman/python-codingbat), [jhonnyisaacc](https://github.com/jhonnyisaacc/codingbat-python-solutions), [in6days](https://github.com/in6days/CodingBat-Python-Solutions) and [PeterHinge](https://github.com/PeterHinge/CodingBat-Python-exercises), plus the [kamyu104](https://github.com/kamyu104/LeetCode-Solutions/tree/47c5654fb1aa8aae1191deb8b2682d173ac2e0fc) and [walkccc](https://github.com/walkccc/LeetCode/tree/9b85aa15e086d0b5dc1ead7184bca547942e6ff6) repositories. The restricted guest reproduced the published observations before generating further checks. Two or more separately sourced implementations had to agree on a new output. Different sources can share code and assumptions. Random perturbations can fall outside unstated preconditions. Disagreement and unavailable implementations reduced the covered sample. No downloaded implementation was passed to the student.

| Tasks with extra evidence | Untouched calls after assistance split | Student passing every call before help | Student passing every call after up to six examples | Unlearned search after help |
|---|---:|---:|---:|---:|
| 53 CodingBat | 1,237 | 3 | 6 | 4 |
| 125 LeetCode | 1,950 | 1 | 3 | 4 |

The CodingBat check released 313 observations to the assisted condition. The LeetCode extension released 732. All results retain the same weights. The assisted method can succeed by using more evidence. It does not get credit for acquiring a new general skill.

[Practice scores](assisted-scores.json) · [LeetCode protocol](../../studies/INDUCE_STRONG.md) · [LeetCode scores](strengthened.json)

### Active evidence and new calls

This follow-up was designed after the primary results. It reused the known tasks and offered the older extra inputs as a pool. The agent simulated candidates, requested up to six replies per task and discarded contradictions. It made 717 requests across 178 tasks. The agent could decline when no candidate survived. A second perturbation generator then produced 4,074 fresh agreed calls on 174 tasks. These inputs were absent from the earlier example and evidence pools. They are new calls on known problems.

| Method | Proposed | Pass original two and fresh calls | Pass every old and fresh check |
|---|---:|---:|---:|
| Unassisted student | 140 | 4 | 4 |
| Fixed evidence, no learning | 76 | 9 | 6 |
| Fixed evidence, learned | 85 | 9 | 6 |
| Active evidence, learned | 77 | 8 | 6 |

The active policy did not outperform the simple control. Requiring all earlier observations before accepting an active answer would have retained eight proposals. Six survived the fresh tests. A small accepted set does not establish reliable confidence.

The later reflection experiment used all older evidence and the earlier proposals. It spent an additional 593,209 proposals across the 178 subjects. On the 174 with fresh checks, 38 proposed programs fit the older evidence and 11 passed all calls. Six of those 11 were absent from the memory bank. The exact affine route was available on three, and one used a newly induced branch partition. This analysis was designed after the earlier scores and had more data and computation. Its 11 passes cannot serve as another independent benchmark.

[Active protocol](../../studies/INDUCE_ACTIVE.md) · [Active scores](active-scores.json) · [Reflection scores](reflect-score.json)

## What the proof machinery established

Of 53 student proposals with eligible scalar input signatures, eight were supported by the translation checker. All eight had a proved Python-to-WebAssembly agreement range covering observed inputs. **None of those eight passed all public examples.** Translation correctness says the two executions agree. They can agree on the wrong function. The distinction matters for this project. A solver also found a concrete disagreement between competing arithmetic hypotheses. This is a reason to seek an observation, not evidence that either answer is correct.

[Math checks](math.json) · [Probe implementation](../../forma/unified_boundary.py)

## Run and inspect

In the Forma directory, the following commands run the read-only project demonstration, check the evidence manifest and reproduce the selected algorithm audit.

~~~powershell
python -B -m forma.unified_trial .\examples\ferry "Calculate the total charge for a wait at the given rate."
python -B -m studies.common_audit
python -B -m studies.common_witness
~~~

The [ferry integration check](demo.json) proposed multiplication, held back one call from selection, verified the printed code and respected the protected-file control. The text reader selects an owner in this preview. The mixed student receives examples from that owner. The benchmark did not include that reader.

The [manifest](manifest.json) records 191 digests including sources, weights, forecasts and grader receipts. Raw archives and records stay under [state/common](../../state/common). The run used separate processes and digest checks on the same machine. This provides procedural separation. It does not provide a secure blind evaluation service. Timing and execution receipts are sealed. Repeating timed training runs requires a fresh research state, and different environments may produce different receipts. All opened cohorts are now development evidence.

## Next decision

Keep the mixed engine as a research prototype. Carry forward verified alternatives when evidence changes. Build training episodes around actual refutations, recovery and an independent final judge. Measure errors at comparable coverage and reject promotion when fresh-call performance fails to improve. The next qualification needs previously unseen executable problems with richer specifications and valid input generators. More time on the same sparse labels is not justified.
