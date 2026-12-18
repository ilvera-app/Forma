# How Forma can have a point of view

[Owner's question](perspectives.md) · [Results](perspectives-results.md) · [Overall design](../design.md) · [Chapter requirements](../../intent/contract.md)

**A proposal for the architecture.** Preserve several judgments until the last decision. Let experience change their influence. An average is useful when choosing between two equally feasible options for a known goal. Before then, an average discards the reason to explore.

Imagine one proposal for a familiar, well-executed website and another that strongly appeals to half the people who see it. An even split of intense reactions and a group of indifferent observers can have exactly the same mean. They imply very different next moves. For the split, discover whose priorities the brief serves. For indifference, try a stronger idea. First rule out the mundane explanation that the preview failed to load.

## What counts as taste

| Decision | Possible evidence | A trap |
|---|---|---|
| Name a function, file or concept | What a new reader predicts, errors at call sites, agreement with nearby concepts | Following the most frequent spelling even when it misleads |
| Organize code and dependencies | Where later changes spread, stability of interfaces, burden of debugging | Treating architectural fashion as a measured improvement |
| Write or explain | Reader understanding, rhythm, precision, voice, recall and preference | Optimizing for longer or more familiar prose |
| Design an interaction | What people notice, hesitation, recovery from mistakes, accessibility, emotional response | Equating appearance in a still image with the experience |
| Decide whether it is good enough | Verified obligations, known risks, cost of delay, predicted gain from another attempt | Calling a pleasant result correct, or endlessly polishing it |
| Explore a vague creative request | Meaningful variation, memorability, purpose, an unexpected solution that still works | Mistaking distance from familiar work for originality or quality |

A broken test is evidence about behavior within the test's scope. A dislike is evidence about one person's reaction in one context. A widely held preference can still be wrong for this project. The training targets and consequences must preserve the difference.

## What a view would learn

Let a view receive a candidate, the present goal hypotheses, project snapshot and constraints, traces of use, and retrieved experience. It predicts a **distribution for each outcome**. Keep separate heads for observable craft, fit, individual response, repeat risk, expected downstream consequences and remaining improvement. Preserve missingness and the scope of any supporting example. Do not copy one liking vote into six labels.

- **At birth** a new session inherits a distribution learned from earlier, permissioned examples. Broad prior knowledge gives Forma a starting judgment. A new customer can have a different opinion. Neither should have to start from a blank model.
- **During a project** a reply updates the relevant distribution. Keep the product's identity, the person's habits and the intent of the present request as distinct scopes. A deliberate exception can expire with a launch.
- **Over a lifetime** allow a view to change its concepts after observing new outcomes. Propose a split when a supposedly homogeneous view makes systematically opposite errors on similar work. Test a merge by the loss of predictive power, minority coverage and ability to ask useful questions. Keep old snapshots and replay existing obligations before promotion. This part belongs to the later learning chapter.
- **Forma's own judgment** is a separately recorded recommendation with evidence, uncertainty and an alternative. Pressure alone need not change it. Refuting evidence should. A valid human direction selects the work within scope. The model may keep an independent recommendation.

The current small studies fit a shared representation with as many as fifty different directions. Their updates change the contribution of the views. Their parameters do not yet develop independently throughout a lifetime. A useful explanation may identify an example or a consequence without translating every learned dimension into a human adjective.

## Computation

For a comparison, let $p_k(r)$ predict the reply for perspective $k$, including ties. Let $w_k$ be its current mass in this particular context. Its contribution changes according to

$$w'_k = \frac{w_k p_k(r)}{\sum_j w_j p_j(r)}.$$

This describes a single hidden preference for an episode. Different contexts may require a different distribution. A designer can simultaneously care about clarity, novelty and warmth. A mixture over whole perspectives cannot by itself identify all of those tradeoffs or distinguish a change of mind from noise.

The implemented disagreement score is the weighted divergence between individual reply predictions and the mixture. It distinguishes disagreement from general uncertainty. The contribution of a single observed reply is $\log(w'_k/w_k)$. In the question study every view has its own update and expected information. The system can estimate whether hearing an answer would change a choice before asking it. This is cheaper than asking whenever there is doubt.

| Signal | Proposed function | Test that can disprove its value |
|---|---|---|
| Curiosity | Look for an observation that could lead to a better decision | Remove it under identical budgets |
| Doubt | Expose an omitted alternative, conflict or missing source | Measure confident errors and needless holds separately |
| Surprise | Reopen a prior belief when an outcome was improbable | Try bad sensors, sudden drift and real exceptions |
| Satisfaction | Stop when the remaining affordable observations cannot improve the chosen outcome enough | Count useful late discoveries lost by stopping |
| Boredom or familiarity | Detect repetition of an underlying strategy, even with new styling | Test if seeking variety destroys quality or continuity |
| Delight | Remember unusual combinations that genuinely worked for this context | Require independent outcomes on future tasks, including failures |
| Concern | Prioritize checking an expensive failure before irreversible action | Test equal-cost changes with very different consequences |

These names describe possible computational functions. Only some mechanisms have been tested. There is no evidence of subjective emotion. A signal can influence which candidate to investigate, how far to search or when to ask. It cannot change a proven condition, make an unknown fact true or authorize an action.

## Creativity with little direction

Keep the strongest conventional solution available. Use the disagreement among views to identify a worthwhile **different route**. A new layout should change what the visitor can do or experience. A new architecture should change the dependency structure or a measurable tradeoff. Give each route the same checks. Keep the creator's argument, the evidence against it and its predicted audience. A lost comparison can be highly informative when different people wanted different things.

The scoring question is whether a small set of alternatives includes more genuinely valuable ideas for new people than the same budget spent repeating slight variations. Measure the first recommendation, the best available option, the actual user choice, work rejected on hard conditions, independent novelty and the cost of exploring. The best member chosen by looking at hidden ratings is a diagnostic upper bound. Only a choice made before seeing those ratings is a prediction.

[Quality diversity](https://arxiv.org/abs/1504.04909) motivates retaining high-performing solutions of more than one kind. [Pluralistic alignment](https://arxiv.org/abs/2406.08469) and [diverging human preferences](https://proceedings.mlr.press/v267/zhang25bx.html) motivate keeping the distribution. None of these papers establishes that fifty is optimal for Forma. [The current evidence](perspectives-results.md) supports preserving differences and testing the cost of extra perspectives. It does not show open-ended creation.

## Boundary with the rest of the system

Chapter 4 should export the brief, disputed meanings, hard checks, recommendation, scoped direction, uncertainty, preferred experiments, unresolved questions, known outcomes and provenance. Chapter 5 can use that object to imagine new alternatives. Later chapters test interventions, verification and training. No preference feedback should erase a prohibition. No critic should be able to alter the independent grader, bury a dissenting view, silently update a person's identity from a one-off instruction, or promote its own simulation to evidence.
