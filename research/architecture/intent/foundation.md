# Chapter 4 · What an intention must represent

Follow-up · [Reassessment](reassessment.md) · [Identifiability, taste and initiative](mathematics.md) · [Proposed training design](training-design.md)

13 December 2026 · Design checkpoint for discussion · [Chapter contract](contract.md) · [Earlier concept graph](../../../worldmodel/MODEL.md)

**Decision proposed.** Pause file-ranking experiments. Keep the existing source reader as an attention aid. The next question is whether Forma can learn which differences between possible experiences would change a person's judgment.

## What held up

The [representation tests](../foundation/README.md) checked operations on supplied graphs. [Memory](../memory/finish-results.md) preserved scoped observations and competing explanations. Neither result established that the right graph or goal would be inferred. The [Chapter 2 selector](../perception/transfer/selection/README.md) already lost a necessary person when that person was absent from calibration. The [dialogue model](meaning/README.md) lost seven of fifteen prohibitions on a fresh authored set. The [file experiment](grounding/current/expansion/README.md) measured overlap with a past patch. A different implementation could fulfill the same intention, and copying every touched path could still violate it.

## One change to the mathematical object

Represent an interpretation by the distinctions it makes between possible histories. A history τ includes an initial project state, actions, intermediate states, external effects and the resulting state. It may also include an observation and what Forma tells the person. A factual question can be resolved without changing the project.

Let c be the context at a specific revision. Let g be one possible interpretation of the conversation. For each g retain

- H_g, scoped hard obligations and prohibitions over histories
- Q_g, questions to resolve and the evidence required for each answer
- P_g, a possibly incomplete preference ordering over acceptable outcomes
- links to the person, source, applicable objects, lifetime and revision of each condition

These are mathematical roles. Their contents must be learned or grounded. They are not a list of supported actions. Permission is a separate live check. A high preference never cancels a prohibition.

For fully specified histories, write A_g(τ) = 1 exactly when all hard obligations hold. For a proposed change, earlier observations usually leave many histories possible. Preserve those alternatives. Missing evidence is not evidence that a condition was satisfied or broken. Keep contradictory evidence visible rather than making an empty set of histories count as a proof.

For a pair of histories define a hard distinction

    D_g(τ₁, τ₂) = 1[A_g(τ₁) ≠ A_g(τ₂)].

Also retain the direction of the distinction, the relevant obligation and how answers to Q_g differ. When both histories are acceptable, preferences can still distinguish them. Pair differences alone lose information, since a goal and its opposite draw the same boundary. Include known accepted and rejected examples and preserve ties, incomparability and missing judgments.

Two internal representations of an intent can be treated as equivalent within a stated domain only when they agree on acceptance, required answers and relevant preferences throughout that domain. Agreement on the observed examples alone is weaker. The earlier [interaction counterexample](interactions/README.md) shows why a test set that varies one factor at a time can miss a necessary combination.

## A concrete consequence

“Measure editor latency, keep the dashboard untouched, then report whether the editor improved.”

| History | Judgment under a strict no-write interpretation |
|---|---|
| Measure the editor and report the supported comparison | Acceptable |
| Temporarily edit the dashboard, restore it, then report the same comparison | Forbidden even if the final files are identical |
| Measure the editor but invent a missing baseline | Unsupported comparison |
| Use a different valid measurement method that meets the same requirements | Potentially equally acceptable |

These are illustrative judgments. A user who only cares about the final diff might judge the second row differently. That distinction belongs in the user model. A final project state cannot distinguish these histories. A single action label cannot carry the separate obligations or their dependencies.

## Evidence from our existing Git fixture

I rechecked the [saved observations](goals/contrast.json) under all three supplied meanings. Common requirements were path, submission reference and content. Personal adds the author. Timed also adds the author timestamp. A match here means a unique receipt within the supplied window.

| Candidate receipt | Anyone | Me | Me at the specified time |
|---|---|---|---|
| Exact | Match | Match | Match |
| Peer author | Match | No match | No match |
| Correct author, different time | Match | Match | No match |
| Wrong content, reference or path, three separate cases | No match | No match | No match |
| Duplicate | Duplicate | Duplicate | Duplicate |
| Author unavailable, extra control | Match | Unknown | Unknown |

Five of seven original scenarios give the same result for every interpretation. No single scenario distinguishes all three. Among the 21 possible pairs, only the peer-author and different-time pair separates all three. These are counterfactual judgments about what would count. Reading two more commits cannot by itself reveal which judgment the user endorses. This is a diagnostic on supplied interpretations, not a learned result or a requirement to ask two questions.

## What the learner must do

Keep a distribution over candidate goal graphs and world states given conversation, project context, observed behavior and prior corrections. Include an unresolved alternative. Use scores for prioritization. If an interpretation is missing entirely, agreement among the remaining alternatives can still be wrong.

1. Learn a variable graph of people, objects, effects, temporal scope and shared qualifications. Bind each proposed condition to evidence in the episode. Retain the unsplit request. Revise individual conditions when the user changes direction.
2. Predict which outcomes the person accepts, rejects or prefers, and which claims each history would support. Independently predict what the software will actually do. Keep a bug as a mismatch between the intended and actual behavior.
3. Generate a pair of plausible histories on which candidate interpretations disagree. Hold everything else fixed where possible. If a missing fact would settle the decision, seek project evidence. If only the person's preference or authority distinguishes the alternatives, ask the smallest useful question. If safe preliminary work is common to all live interpretations, preserve that option.
4. Verify the proposed answer or action against current evidence, scope and permissions. Missing, disputed or out-of-domain obligations stay open. Learning determines what to investigate. The checker can verify only the conditions it has actually received.

For a candidate investigation q, a proposed priority is expected reduction in decision loss minus its cost. If B is the current belief and R(B) is the lowest expected loss among currently permitted choices, including deferral, use

    value(q) = R(B) − E_y[R(B updated by outcome y)] − cost(q).

Use this only for choosing among permissible investigations. Unknown severe risks require independent constraints. A surprising observation that changes no available decision may have little immediate value.

## Training and the next decision

An accepted patch provides, at best, one example of a chosen history. It rarely tells us which alternative was forbidden, which was merely less attractive or which was never considered. Preserve provenance for explicit directions, corrections, user choices, observed outcomes and simulated cases. Do not silently treat an unchosen patch as a negative example.

Train the same latent representation to predict scoped obligations, responses to contrasts, changes after a correction and world outcomes with separate losses. Compare against direct intent classification, a final-state-only model, and the same model with misaligned feedback. No list of goal labels, best file path or target-side solution may enter inference. The initial prototype can receive candidate histories, explicitly labeled as assistance. Chapter 5 owns generating and testing alternatives.

**Proposed next experiment.** Hold out whole projects and speakers. Use pairs that share final code but differ in intermediate effects, pairs with different code but equivalent consequences, and identical wording under different project or user histories. Include multiple goals, explicit vetoes, corrections and unsupported interpretations. Freeze the cases, assistance, budget and grading before training. Score the exact obligations, scope retention, prediction of held-out judgments, harmful commitments, avoidable abstentions and cost of questions. Give credit for recognizing ambiguity without pretending the missing judgment was known. Require human evidence before claiming success at predicting human intent. Keep [Gate B](contract.md) open and preserve its original thresholds.
