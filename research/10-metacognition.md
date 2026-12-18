# When should Forma question its own understanding?

12 December 2026 · Research recommendation, not an agreed design · [Experiment plan](meta-plan.md) · [Prediction test](metacognition.py) · [Results](meta-results.txt) · [Blind-spot audit](meta-audit.py) · [Audit results](meta-audit-results.txt) · [Proof example](midpoint.py) · [Solver output](midpoint-results.txt)

**Recommendation.** Keep one shared world and allow several ways to represent it. Change how Forma spends attention. For each consequential decision it should track what must hold, why its current view might fail, and which action could settle the question. Learn those last two predictions separately. Preserve an independent way to challenge even confident answers.

## Why the dimensions matter

Maths and hardware knowledge are entire ways of understanding a situation. An individual numerical coordinate in a model has no such guaranteed meaning. Rotating a representation can redistribute a useful distinction over many coordinates without changing what the model knows. Our [earlier rotation test](08-changing-representations.md) illustrates this. Test whether removing a view changes a decision, the cost of reaching it or the ability to prove it. Test combinations as well. A rarely used constraint may be indispensable.

For example, consider the midpoint between two unsigned 32-bit addresses. Mathematics specifies the result. Hardware arithmetic tells us what an instruction can compute. The relationship between the two exposes a bug. Neither the average popularity of a feature nor a preference for simple code should decide whether overflow matters.

## Experiment 1 · What exactness buys us

I wrote two candidate formulas and asked Z3 to find any input where they differ from the floor of the mathematical mean. The reference adds in 33 bits, enough for two unsigned 32-bit numbers. The candidates use wrapping 32-bit operations and logical right shift. The tests use [fixed-width bit-vector arithmetic](https://microsoft.github.io/z3guide/docs/theories/Bitvectors/).

| Claim | Solver verdict |
|---|---|
| (lo + hi) >> 1 works whenever lo ≤ hi | Refuted. For 1 and 4,294,967,295 it yields 0 instead of 2,147,483,648. |
| The same formula works if the sum fits in 32 bits and lo ≤ hi | Proved in the model. |
| lo + ((hi − lo) >> 1) works whenever lo ≤ hi | Proved in the model for every ordered pair. |
| The latter formula works after dropping the ordering requirement | Refuted. For 2 and 0 it yields 2,147,483,649 instead of 1. |

When lo ≤ hi, the difference fits and adding half of it cannot exceed hi. That is why the ordering condition matters. A caller that cannot establish it cannot simply inherit the guarantee.

**Simulation, proof and intent answer different questions.** A simulation follows a model under chosen conditions. Symbolic proof can cover every permitted case. Neither by itself establishes that the real deployment satisfies the assumptions or that rounding down was what the user wanted. With unknown scheduling or external inputs, proving an invariant across all allowed paths may be more useful than forecasting one path. The [seL4 proof assumptions](https://www.sel4.systems/Verification/assumptions.html) illustrate how seriously verified systems treat the boundary between the model and its environment.

The solver checked a hand-written example. Forma did not discover the arithmetic, choose the word size, infer intent or verify actual hardware. The research target is whether it can discover the missing condition itself and follow its consequences into other parts of the project.

## Experiment 2 · Can a learner recognise its own limits?

We repeated the [previous experiment's](09-inventing-representations.md) prediction task using archived JavaScript results. For each function, predict which of 128 hidden pairs of inputs yield matching encoded outputs. The cheap reader sees only equality comparisons among eight earlier outputs. The detailed reader sees comparisons among 32. Both use a regularised linear predictor. This is intentionally a very restricted view.

We trained those readers on 3,442 functions. On 885 different functions we recorded their mistakes and the improvement or harm from switching readers. Two small tree ensembles learned to forecast those quantities independently using only cheap information. The final set had 1,037 functions from 64 packages, after removing 43 matching histories. Its packages were absent from both training stages. The corpus and earlier results were already familiar, and related code can remain.

At decision time only 259 functions could receive 24 extra observations. We scored alternative policies on the same recorded cases. Ties are averaged over possible choices. We checked that masking the detailed test observations and hidden answers left the allocations unchanged. All detailed outcomes were computed offline for evaluation. This is a simulated observation budget, not a measured runtime speedup.

| How the 259 slots were spent | Mean squared probability error ↓ | Equal weight per package ↓ |
|---|---:|---:|
| No extra information for anyone (0 slots) | 0.047618 | 0.047861 |
| Prefer functions with many different outputs | 0.046749 | 0.047119 |
| Random, expected | 0.043857 | 0.044207 |
| Simple uncertainty from the cheap predictions | 0.038512 | 0.038937 |
| Learned prediction of current error | 0.038440 | 0.038445 |
| Learned prediction of improvement | 0.038220 | 0.038662 |
| Extra information for everyone (1,037 slots) | 0.032560 | 0.033228 |
| Best possible assignment with hindsight (259 slots) | 0.030769 | 0.031618 |

The learned improvement estimate cut error by 12.9% relative to random allocation. Its small advantage over simple uncertainty was inconclusive. The paired package bootstrap interval for error saved versus random was [0.00385, 0.00742] and versus uncertainty [−0.00048, 0.00109]. These are conditional on this split and allocation. The second column uses the preselected function-weighted score. This is Brier error, not percentage incorrect.

**Recognising trouble was easier than choosing a remedy.** The current-error forecast correlated 0.73 with actual error. The improvement forecast correlated 0.30 with actual gain. The quarter selected by predicted error contained about 65% of total initial loss. Simple uncertainty found about 64.5%. The average error forecast was optimistic, 0.0409 versus 0.0476 observed. Switching to the detailed reader made 163 functions worse. Extra information can be ignored in principle, but the fitted reader did not always use it well.

### What the learner could not see

In the follow-up audit only 53 distinct cheap patterns represented the 1,037 functions. The largest group comprised 641 functions where all eight recorded outputs differed. The error predictor assigned them all about 0.006 expected loss. Individual realised losses ranged from 0.0008 to 0.318. The detailed reader helped 595 and hurt 46. No deterministic policy restricted to that shared pattern can distinguish those cases individually.

Across all groups, 975 functions shared a cheap pattern with at least one case where switching readers had the opposite effect. This does not imply 975 mistakes. It identifies an information bottleneck. Even an oracle assigning the best average answer to each cheap pattern on the test set would still have 0.03622 loss. With 32 observations the corresponding lower bound was 0.01609. Neither bound is a deployable method.

Of 75,379 predictions with scores at most 0.01 or at least 0.99, 524 were wrong across 93 functions. In 269 of those mistakes another function with the same cheap pattern had the opposite answer for that question. The clipped scores are not calibrated certainties. Independent audits remain valuable even when every learned region agrees.

## What to change in the architecture

**Before acting**, let the brain record four things about a proposed decision. What would count as success? Which assumptions does it rely on? Where has this version of Forma failed in similar situations? What would each available investigation cost and change? Store these predictions before seeing the outcome so later reflection cannot rewrite its history.

**During reasoning**, put learned representations and exact checks in the same loop. A failed proof attempt may signal a missing assumption, an inadequate proof strategy, an unsupported operation or a real bug. A concrete witness can rule out a claim. A timeout cannot. Missing user priorities require a different response from missing hardware semantics.

**Between tasks**, replay selected experiences with alternative actions. Learn the difference between the error expected before and after each action. Include the price of reading, simulation, verification and delay. Deliberately sample some confident cases and unfamiliar environments, or the teacher will only learn about failures it already suspects. When two histories look identical yet demand different decisions, search for what the common representation erased.

**When updating the brain**, compare old and new views on previously solved work, corrected misconceptions, new projects and unfamiliar combinations of assumptions. Keep a versioned fallback. Use formal obligations for exact guarantees, and separate evidence for preference and performance. A permanent improvement requires gains across later rounds after accounting for the cost of practice. This study trained a monitor once. It did not demonstrate sustained self-improvement.

The [human literature on confidence and information search](https://pubmed.ncbi.nlm.nih.gov/36757948/) motivates separating confidence from the decision to investigate. [Learning to defer](https://proceedings.mlr.press/v119/mozannar20b) and [active feature acquisition](https://arxiv.org/abs/1809.11142) study related decisions. [Research on distribution shift](https://arxiv.org/abs/1906.02530) gives a reason to challenge confidence in unfamiliar settings. The proposed architecture is our synthesis.

## What deserves the next experiment

Give Forma several ways to resolve a consequential uncertainty. Include retrieving discarded details, choosing a new execution, asking for a scoped proof and leaving the issue unresolved. Test unfamiliar package families where the same surface behaviour hides different causes. Include the strong simple uncertainty baseline and a policy that always uses the same investigation. Keep tools available to every method. Withhold the correct cause, the relevant assumption and which tool will help. Score correct decisions, harmful confident answers, unresolved cases and total cost. Evaluate separately on tasks where a mandatory proof is required.

Start with discovering which question would reveal the missing distinction. Defer a larger neural architecture until a learned choice beats the simple uncertainty baseline on fresh projects.

The first audit imported NumPy before the thread settings took effect. The gain score shifted from 0.038220 to 0.038250, leaving the conclusion unchanged. After moving the import, the [repeat](meta-audit-repeat.txt) reproduced the original policy output exactly.

## Reproduce

Run from the workspace with Python, NumPy, scikit-learn and z3-solver. The audit repeats the main replay. The scripts read archived outcomes and never execute package code.

```powershell
python Forma-research/midpoint.py
python Forma-research/metacognition.py
python Forma-research/meta-audit.py
```
