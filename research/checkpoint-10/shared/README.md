# When should Forma zoom in?

12 December 2026 · Open research inside Checkpoint 10

**Proposal.** Keep a history of what changed, under which conditions, with links to the evidence and to alternatives from the same starting point. Give each question a small view of this memory. A concept can have many such views. Keep goals, preferences, imagined events and observed results separately identifiable.

The interesting test is whether the machine can show us exactly what its current view has forgotten, recover one useful relationship and reuse it elsewhere.

## Two useful rules broke. A third worked across both worlds.

A document save times out. Four branches from the same state wait, resend, compare revisions or try to suppress duplicates. In [version A](world.py) the last strategy checks the whole journal. In [version B](world_v2.py) it checks only the newest entry. Everything about the resend branch stays the same.

We asked for the fraction of cases where resending both makes the desired text visible and leaves duplicate writes. The summary contains the individual rates, including both resend rates. It lacks their overlap. We supplied a search over linear combinations and pairs of outcomes from other branches. We used the true overlap on development histories to check candidate equations.

Let R mean desired text visible after resend, D visible after duplicate suppression, W original request present after waiting, V visible after waiting. Each term below is a rate. AND joins outcomes from the **same starting situation and scheduled future**.

| Experience used | Recovered rate of visible duplicates after resend | A errors / 72 | B errors / 72 |
|---|---|---:|---:|
| A | R − D + (W AND V) | 0 | 14 |
| B | W AND D | 14 | 0 |
| A and B together | R − D + (W AND D) | 0 | 0 |

[Paired experiment](paired.py) · [Output and examples](paired-results.txt) · [Rule search](repair.py) · [Version results](repair-results.txt)

For example, the original write committed and another person edited just before recovery. Resending produced a visible duplicate in both worlds. A respected the earlier write and left the other person's edit visible. B missed the earlier write and wrote again. Only the duplicate suppression branch changed, yet A's shortcut for reasoning about resend now gave zero.

We executed all 72 combinations of the action-relevant schedule settings on DiskCache, in order A → B → A. Twenty changed the duplicate suppression outcome vector. All other branch vectors stayed identical. Returning to A restored every outcome. The pooled equation needed no version input. It also reconstructed the answer on 1,200 replay rows per version with zero errors. Using A's equation on B missed 256. Using B's on A missed 259.

**Scope.** This is reconstruction from branch outcomes. A live engineer at the timeout would still have to estimate those outcomes. The search used 17 distinct patterns per version, 21 combined. Replay rows repeat patterns. We designed the intervention, requested the question and reran the search. These are exploratory checks on a controlled fixture. The system has yet to discover a change autonomously or demonstrate transfer to an independent project.

## How to prove a summary lost something

Imagine two code methods which each succeed half the time. If they succeed together, trying both solves half the cases. If they cover each other's failures, trying both solves all cases. With a perfect checker and a second attempt costing 0.1 per case, the preferred choice flips. We found all four patterns in archived code results and constructed equal-weight examples. The weights illustrate ambiguity. They do not measure actual prevalence.

For a finite set of known outcome patterns, give each pattern a row in M. Columns are remembered quantities, including a constant. For mixture p, the summary is m = pᵀM. A question q gives a value per pattern.

* If q = Mw, the answer for every mixture is mw.
* Otherwise there is a vector d with dᵀM = 0 and dᵀq ≠ 0. The constant makes d sum to zero. Normalize the positive and negative parts separately. These give two possible memories with identical summaries and different correct answers.
* Zoom in by reading a distinguishing quantity from linked episodes. If the pairing has been lost, keep the question open. A new pattern requires checking the equation again.

This is exact for linear expectation summaries over all mixtures of the stated patterns. It says nothing about whether those patterns cover reality. [Ambiguity examples](limits-results.txt) and [revision checks](revision-results.txt) show one additional overlap was enough to separate the two cases in each domain. The revision test also checks that imagining a change leaves recorded evidence intact.

## How much did sharing buy?

[Initial protocol](plan.md) · [Frozen view](frozen.txt) · [Decisions](results.txt) · [One history](trace.json)

We trained on 1,800 SQLite histories before introducing the three goals. The tree chose two observations from nine supplied fields to predict outcomes. In 1,200 DiskCache replays the same view switched decisions 459 times when the goal moved from recording the request to preserving edits. One history recommends duplicate suppression for a receipt, resend for display and waiting to protect edits. We supplied the goals and costs. Learning taste remains open.

Mean regret against hindsight was 0.070078 for the shared view, fixed pair, per-goal specialists and independent outcomes alike. One read scored 0.083788 and no reads 0.095779. Of 149 distinct evaluation snapshots, 118 had appeared in development.

[Follow-up protocol](joint-plan.md) · [Paired scores](limits-results.txt) · [Growth test](growth-results.txt) · [Transfer](transfer-results.txt)

* On 160 save questions, 10 independent quantities plus normalization answered 116. Five extra quantities resolved the other 44, including 39 through reuse. Some questions are redundant by construction. On five archived code methods, all ten pairs needed separate quantities.
* Across 40 exploratory save goals, preserving joint outcomes improved utility by 0.00380 over independence, with a paired 95% resampling interval of 0.00323 to 0.00439 over 400 schedule groups. On 65 code owners the difference was 0.00419 with an interval of −0.00108 to 0.00944. A fixed pair scored slightly higher than the shared method on code. No clear code win.
* Removing one save pattern at a time broke extrapolation in 13 of 17 trials. A complete histogram can answer the same questions on known patterns. No speed or storage advantage has been established.

## Next decision

[Follow-up experiment · Learning what to retain before seeing the questions](blind/README.md) tested this proposal on Python call histories. It includes a failure when histories are mixed and an update that kept earlier codes readable.

Test whether Forma can choose what to retain **before** knowing the next questions. Freeze the memory budget, questions, independent project split and scoring before qualification. Compare full replay, histograms, learned compression at several training sizes and specialists. Charge for reads, recomputation and storage. Measure wrong confident answers, decisions, recovery after change and reuse across goals. Require evidence that a learned view earns its cost. Keep the [whole checkpoint](../README.md) open for intent, taste, self-knowledge, imagination and project-scale reasoning.

To repeat the core check in this directory on Windows, run python -B paired.py with NumPy, SymPy, psutil and the workspace DiskCache source. It reads the saved development and evaluation histories and models.json, then runs the paired schedules in temporary storage. The other scripts and text outputs preserve the exploratory sequence.
