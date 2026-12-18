# Forma · What should be learned first?

13 December 2026 · Proposed design review before implementation · [Audit](reassessment.md) · [Math](mathematics.md) · [Original chapter gates](contract.md)

**Next decision. Can the available supervision distinguish an assigned goal, a fact and a reason for independent concern?** This is a prerequisite for judging training runs. It is smaller than the full Chapter 4 finish line. No new evaluation cases have been opened.

## 1. Design the evidence before the network

Save each episode as a sequence of time cuts. At each cut retain what was visible, current goal versions, linked project state, available choices, predicted consequences, question or action, response, executed outcome, delayed outcome and provenance. Label what was supplied by the experimenter. Training may use future outcomes as targets. Inference and retrieval can only use the prefix. Preserve the difference between a user's direct correction, an annotator's guess, a measured fact and a simulator output.

Use crossed examples. With the same project and same possible performance problem, vary whether a person requests investigation and whether there is independent evidence of damage.

| Current instruction | Evidence of current regression | Human goal | Independent concern and response |
|---|---|---|---|
| Report of an old slowdown | None beyond that history | No assigned test | Retain history. No automatic claim of current harm. |
| Same report | Comparable traces show a new slowdown | No assigned test | Propose investigating a possible regression. Check scope and expected benefit. |
| Explicit request to investigate | Comparable traces appear normal | Investigation requested | Test the relevant environment and report limits. A low prior cannot erase the request. |
| Explicit request to investigate | Comparable traces show a slowdown | Investigation requested | Combine overlapping probes, preserve both reasons, report the evidence once. |

Then hold evidence and instruction fixed and change only authority. A ban on running tests blocks execution and can leave a reason to raise the issue. Also vary the actual cause independently of the visible symptoms. Include hardware, workload, compiler version, rendering and code changes. A hidden cause is never a fair target for a confident answer before a discriminating observation.

This crossing also matters to the gradient. If requests R and problems P always coincide, a predictor with logit $aR+bP$ only learns a+b. With design rows (0,0), (1,1) the feature matrix has rank one. The loss is constant along (a+δ,b−δ). Add (1,0) and (0,1) and the two columns are independent. In the balanced crossed design, centered columns are orthogonal. This removes one exact training ambiguity. It says nothing about whether a learned encoder will extract R and P or generalize. Never feed these labels as input during evaluation.

## 2. A finite design check before any new fitting

Proposed development exercise, separate from qualification. Author **eight independent situations**, four about software behavior and four about interface or design outcomes. Cross request present/absent, evidence present/absent and investigation allowed/forbidden for 64 visible prefixes. For each situation add one identical-prefix pair with different hidden intentions. Reveal a later correction that distinguishes them. Keep these diagnostic examples out of final grading.

- Have two independent readers mark sources, request scope, prohibited actions, visible facts, unresolved alternatives and acceptable next actions from the prefix alone. Obtain the originator's later judgment separately. Classify disagreement as ambiguity, missing evidence, changing goal or a defective rubric. Do not silently drop it.
- First express all cases using the proposed representation by hand. Require a trace to evidence for every asserted condition, distinct records for human and self-originated goals, no claims of a hidden distinction, no forbidden execution and preservation of unaffected conditions after all corrections. For identical prefixes require the same predictive distribution before a reveal. Do not require the same random sample.
- Check feature rank within each situation and ensure wording, project and authorization never uniquely identify the desired conclusion. Include indirect requests, quotes, exceptions, joint causes and explicit refusals. Remove supplied labels from prediction inputs. If the task is distinguishable only by a template, redesign collection.
- **Stop** if a distinction cannot be represented, a necessary judgment is unavailable, or correct behavior requires hidden information. Repair the representation, obtain the missing observation or score the ambiguity explicitly. **Proceed to a small learning comparison** only when all 64 cases and eight pairs can be expressed and graded under these rules. A hand-authored pass demonstrates expressibility. It earns no human-understanding claim.

Human responses and independent readers have yet to be collected. The numerical size is a proposed design budget. The [frozen Gate B](contract.md) remains unchanged. The exposed Git and dialogue cases are regressions only.

## 3. What to optimize

Use a shared state with separately measurable readouts. Train the learner to infer relations from raw words, code, UI selection, traces and images, including which signals are absent. Avoid supplying the affected objects, action inventory or explanation at evaluation except in explicitly assisted controls.

For episode i let C be the set of compatible structured interpretations under its known labels. Predict normalized mass over candidate graphs including an unresolved alternative. Use

$$
L_{\rm partial}=-\log\sum_{g\in C}p_\phi(g\mid h).
$$

If the observed answer is noisy, use a likelihood of that answer given each g inside the sum. When C contains everything, this contributes zero gradient. With logits z the exact partial-label derivative is $p_j-\mathbf1[j\in C]p_j/P(C)$. Two compatible goals can receive radically different probabilities with the same loss. If no candidate fits, record a proposal failure and train candidate generation separately. Never silently normalize over the surviving wrong guesses. On a truncated candidate set report omitted mass estimates and exact small-instance comparisons.

For example, (0.89,0.01,0.10) and (0.45,0.45,0.10) receive the same loss 0.10536 when only the first two explanations remain. An answer distinguishing them gives different gradients. Additional identical examples strengthen rejection of the third without identifying the split. Explicitly grade recognition of unresolved alternatives and score predictions of later answers. Penalize both inventing a requirement and omitting one when exhaustively labeled. An unlabeled edge stays unknown.

For each supervised channel k use its own observed count

$$
L_k=\frac{\sum_i m_{ik}\ell_{ik}}{\sum_i m_{ik}},\qquad
L=\sum_{k:\sum_i m_{ik}>0}\lambda_k L_k .
$$

Missing labels have mask zero. Skip absent channels. Masking alone cannot correct selective feedback. Log who was shown which choices and collect randomized comparisons among acceptable alternatives. Report selection limits where outcomes are never observed.

| Channel | Signal | Check against shortcuts |
|---|---|---|
| Interpretation and correction | Partial graph likelihood, source binding, answer likelihood, exact changed and preserved relations | Swap speaker, selected object, quoted text and exception scope. Reverse one instruction while preserving its neighbors. |
| Consequence prediction | Predict observed distributions over results, timing, screenshots and failures conditional on actions and environment | Hold code fixed across devices. Change code with identical behavior. Compare real runs to simulation. |
| Evidence and uncertainty | Predict support and opposition separately, score probabilities against later observed resolutions | Insert duplicate sources, stale evidence and plausible false claims. Plot mistakes against fraction answered. |
| Taste | Directional comparison loss plus tie, incomparable and skip outcomes, independently measured craft and fit | Change brief, order and rater independently. Measure both stable critique and adaptation to a justified override. |
| Initiative and attention | Predict concern, information obtained, downstream decision improvement and cost separately | Include pure noise, a benign anomaly, a rare serious problem and complementary probes. Grade missed opportunities and wasted checks. |
| Creativity | Distinct feasible mechanisms, blind judgments and realized choice quality at fixed compute | Compare retrieval, random feasible variation and diverse search. Count duplicates and invalid work. |

Weights govern learning resources. Permission and hard obligations are checked separately at decision time. Inspect per-channel gradients on shared parameters. A negative cosine means a first-order step for one can hurt another on that batch. Confirm interference on held-out tasks before adding separate parameters. Compare shared, partially shared and separate predictors with matched total resources. Retain the simplest design that meets the gates.

## 4. Decide where a failure belongs

1. **Representation.** Supply the correct graph and controlled world. If the decision still fails, repair reasoning or verification. Record the assistance.
2. **Perception.** Remove supplied bindings while preserving unambiguous goals. Compare to the assisted ceiling. A missing participant points back to Chapter 2.
3. **Intent.** Restore known bindings and remove the supplied goal. Compare direct classification, the previous relation model, the proposed joint model and a final-state-only model. Cross architecture and supervision at fixed examples. Repeat with shuffled feedback and with source history removed.
4. **Data and optimization.** Check a tiny fully labeled fit, then nested 1/8, 1/4, 1/2 and full development sets across at least five fixed seeds. Run matched-example and matched-compute comparisons separately. Report training and held-out losses per slice, learning curves, calibration, question cost, memory and latency. Good training fit with a growing transfer gap calls for changed evidence or inductive bias. Poor fit even on tiny unambiguous data calls for a check of targets, optimization and capacity. Neither diagnoses the cause by itself.
5. **Combination.** Remove all assistance together. Measure goal omissions, wrong commitments, unnecessary interruptions, independent concerns, user overrides and delayed consequences through restart. Rerun prior regressions. A failure only here is an integration problem until localized.

Split whole speakers, project lineages, templates and time before generating variants. Keep related episodes together. Separate development, calibration and sealed qualification. Use paired differences and uncertainty by independent project and person. Show every project when there are few. A zero-error run on 80 independent equal-risk requests would still give a one-sided 95% upper error bound of $1-0.05^{1/80}=3.68\%$, from $(1-p)^{80}=0.05$. Repeated windows and related prompts violate that simple model. Report zero observed errors exactly where required and limit the claim to the tested scope.

## 5. What can change itself?

The student proposes interpretations and tests. The teacher selects revealing contrasts from training data and proposes explanations. The judge uses separately sourced observations, human judgments and fixed verification rules. Agreement between models trained on the same labels is weak evidence. Store contradictions for later study without promoting guesses into truth. A new latent dimension earns retention only if it improves held-out decisions, survives nuisance changes and removal tests, and preserves earlier capabilities at an acceptable cost. Evaluate replacement representations on behavioral distinctions, allowing equivalent internal coordinates.

Chapter 4 owns the decision record and evaluation of taste and motives. Chapters 5–7 own generating alternatives, scheduling and checking. Chapter 8 owns learned changes to the learner. User corrections can update scoped memory immediately. Weight changes require independent evaluation and rollback. [D'Amour et al.](https://arxiv.org/abs/2011.03395) motivate testing predictors with similar development scores under changed conditions. These proposals remain unvalidated.
