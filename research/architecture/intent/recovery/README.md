# Find the obligation every reader missed

13 December 2026 · [Protocol](protocol.md) · [Measured results](results.json) · [All decision traces](traces.json) · [Faults](guards.json)

**The reader got 481 of 552 right on its own.** With a simulated judge that answered yes or no about imagined plans using the written answer key, the recovery procedure found every listed action and restriction in 552 of 552 cases. This includes all 30 cases where the right answer was absent from the three proposals, and all 16 cases where the readers agreed on the wrong answer. This is a result about information recovery under stated assumptions. No human answered the questions. This does not improve the independent language score.

For example, all three readers saw only an editing ban in “Tell me if anything breaks without changing the code.” The archived answer also required a test. On [case 11](traces.json) a plan with no testing failed the simulated judgment. The algorithm recovered the missing test and the editing ban in eleven queries. In practice the requester's interpretation could differ from the archive, and a passing test by itself does not establish that the person assigned testing.

## The useful mathematical result

Each slot combines one named item and one supported action. Suppose that a plan is acceptable exactly when it includes all required slots $P$ and no forbidden slots $N$. The sets are disjoint. A free slot has no constraint in this formula. It carries no authorization. Find any accepted plan $A$. For any subset $B$ of slots,

$$
\operatorname{accepted}(A\triangle B)
\quad\Longleftrightarrow\quad
B\cap(P\cup N)=\varnothing.
$$

Flipping any binding in an accepted plan breaks that requirement. Flipping only free slots preserves every requirement. This makes one yes answer sufficient to clear a whole group. A no answer directs the next check to a smaller set. The sign of any confirmed constraint is determined by its presence in $A$. [Implementation](recover.py)

**When the reader is right, the method is optimal in the number of yes or no checks for this class.** Suppose the true goal fixes $k$ slots and has at least one free slot. We can certify it with $k+2$ checks. Start with the minimal plan, flip each proposed binding once, then flip all free slots together. The lower bound follows from two facts.

1. For each binding, dropping just that binding creates a distinct rival. An answer that separates it from the goal has to reject a plan that violates only that one binding. No such plan separates two of those rivals, so at least $k$ rejected plans are needed.
2. Take a free slot. Requiring and forbidding that slot give two further rivals. Each agrees with every rejection. To rule out both we need at least two accepted plans, one on each side.

If every slot is fixed, one accepted plan and $k$ rejections suffice. This bound counts queries, without considering how hard a plan is to judge. A proposal can be wrong. The search for an accepted plan can then be expensive, and the algorithm can decline.

## What did the learned prior save?

| Recovery method | Total judgments | Median | 95th percentile | Solved within 4 | Within 12 |
|---|---:|---:|---:|---:|---:|
| Test every slot after finding a plan | 18,451 | 37 | 37 | 0 | 0 |
| Binary splitting without a reader | 7,564 | 15 | 26 | 106 | 240 |
| Reader only suggests a first plan | 6,613 | 14 | 21 | 106 | 259 |
| Earlier reader guides all checks | 2,364 | 4 | 10 | 438 | 542 |
| Revised reader guides all checks | **2,269** | **4** | **10** | **475** | **543** |

All methods eventually recovered these 552 sparse targets. The revised reader saved 70.0% relative to unguided splitting and 4.0% relative to the earlier reader. The 71 incorrect proposals cost 636 judgments, with a median of ten. Nine would still be unresolved at twelve. The evaluation counts every judgment equally, including unrealistic proposals that toggle many actions. No human time saving is established.

## What breaks the guarantee?

- [Finite check](evaluate.py) covered every target and initial proposal through five slots, including dense targets. Of 66,429 combinations, 61,651 were recovered and 4,778 withheld because the bounded search found no accepted plan. No returned answer was wrong. Every one of the 363 correct initial proposals respected the check bound.
- [Reliability trial](guards.md) used one deliberately wrong observation in every possible position of the protected clean paths. The unprotected control returned 2,208 wrong answers and withheld 61 across 2,269 positions. With a trusted bound of one bad reply in the entire session, two independent observations per question suffice until a disagreement. A third then settles the issue and the single fault is spent. The [guard](guards.py) recovered all 4,538 scheduled faults using 43,920 readings, versus 74,226 for unconditional triplication. All 2,760 missing, repeated, stale, mismatched and unsupported controls were withheld. These are repeated schedules on the same examples. Two sources giving the same wrong answer defeated the guard.
- An interaction can hide from the group check. If two actions must have the same value, neither and both are acceptable. A fast check can mistakenly infer that both are free. [Complementary partitions](guards.py) exposed this case, covering all 31,080 assignments to pairs of free positions over widths 2 to 36. They cost 8,616 simulated checks on the full archive. They still missed the opposite error when the reader proposed that both actions were forbidden. An acceptable plan beyond the proposed region was never queried. The method cannot certify arbitrary interacting goals.

**Architecture decision.** Use learned interpretations to reduce search cost. Preserve unknown conditions beyond the reader's initial proposals. A verifier can certify a mechanical outcome only in its declared scope. Only an independent source can establish the human meaning behind it. In this experiment a separate simulator supplies that meaning. No result here is an action grant, a fresh human observation or an input to training.

Run both checks from this folder. They compare with the persisted results and fail on differences.

~~~powershell
python -B evaluate.py
python -B guards.py
~~~
