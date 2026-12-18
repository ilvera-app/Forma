# Five questions about a software intelligence

12 December 2026 · Research proposal for discussion · [Evidence from two new measurements](05-measurements.md)

**Recommendation.** Keep the experiences separate. Let the model learn when to connect them, what to predict from them and when a distinction matters. Treat a concept as a revisable explanation that helps the brain choose an action and anticipate its consequences.

Two JavaScript functions in our archive share the name `capitalize`. They agreed on the first 480 stored inputs. For an empty string, one returned `undefined` and the other returned an empty string. Both can teach us about capitalisation. Whether we can substitute one for the other depends on the caller. The caller might distinguish a missing value from an empty field. We need to discover whether it does.

That last step is where software intelligence meets world understanding. Running a function tells us what it does. Following its effects tells us who notices. Understanding the person's goal tells us whether the difference matters.

## 1. What is the smallest unit of intelligence?

There is no established universal atom of intelligence in the research reviewed here. A stored experience alone cannot choose what to investigate. The smallest useful information unit I would try is **a relationship in context, with a way back to its source**. The smallest useful process is a loop that predicts, chooses an action, observes a consequence and revises its understanding.

A relationship can be as small as “this call produced that value under these conditions”. Another relationship can be about that claim, such as “this caller relies on it” or “the user prefers the opposite”. A thought can link details from several senses without flattening them into one score.

| Input to Forma | What it could contribute | Where it can mislead |
|---|---|---|
| Code, types, history and documentation | Structure, promises and proposed reasons | Comments age and names can coincide. |
| Runtime traces, failures and resource counters | Observable effects, cost and timing | A trace covers one situation. |
| Screens, audio and interactions | What reaches the person using the software | A visible result can hide lost state. |
| Requests, corrections and choices | Intent, priorities and taste | Approval can depend on context and available alternatives. |
| Controlled interventions | Evidence about what makes an outcome change | Several things may change together. |
| Simulation and internal signals | Possibilities, uncertainty and reasons to investigate | A simulator can share the learner’s blind spots. |

**Shared form does not require identical storage.** An audio sample can stay audio, a trace can stay exact, and both can refer to the same event. A learned representation could make related experiences easy to find. A stable reference could recover what actually happened. This lets several regions use one shared thought while each processes the relevant evidence differently.

Research basis. [Lambon Ralph and colleagues](https://www.nature.com/articles/nrn.2016.150) distinguish conceptual representation from the control of how knowledge is used. [ImageBind](https://arxiv.org/abs/2305.05665) demonstrates alignment across six input types. Neither result establishes a universal code for intelligence or the correctness of a match.

## 2. How do these pieces become a concept?

**Proposed learning rule.** Group experiences when doing so helps predict consequences in new situations. Keep a finer distinction whenever it changes a decision. A single event can participate in many overlapping concepts.

1. Encounter two functions through different views. Their names, examples and callers provide clues.
2. Form a tentative common idea. Predict which results would transfer between them.
3. Find a situation where plausible explanations disagree. For the recorded example, empty input separates the functions.
4. Follow the difference into callers. A caller that accepts only nonempty strings may never encounter it. Another might erase a saved value.
5. Keep the shared idea and record the boundary. Reuse an implementation only when the boundary is satisfied.

This permits a hierarchy without forcing one permanent tree. The same function could participate in text handling, data preservation, localisation and interface consistency. A new task could reorganise attention across all four.

A concept earns its place if it improves prediction, transfer or decisions on unfamiliar projects relative to remembering examples alone. A label that just repeats a function name fails that test.

[Slot Attention](https://arxiv.org/abs/2006.15055) demonstrates learned grouping of visual inputs. [Graph networks](https://arxiv.org/abs/1806.01261) provide a way to compute over relationships. [Research on causal representations](https://arxiv.org/abs/2102.11107) explains the difficulty of recovering useful causal variables. Discovering software concepts with these mechanisms remains an open problem.

## 3. How does experience develop into meaning and taste?

**Give experience different lifetimes.** A single counterexample may require an immediate change in belief. A durable skill should usually earn trust across many situations. A preference may be specific to one person.

| Memory role | What it preserves | How it might change |
|---|---|---|
| Working and project | Current focus, the complete project index and a coarse overview | Recompute affected summaries as decisions change. |
| Episodic | A particular run, correction or failure | Append the new episode and link any correction to its source. |
| Semantic and associative | Reusable concepts and related experiences | Learn which relationships transfer, and where they break. |
| Procedural | How to investigate, build or check | Practise on unfamiliar cases and measure skill retention. |
| Preference and emotional | Who valued an outcome, under what trade-off, and which signals directed attention | Learn from choices and later consequences. |
| Prospective | Unfinished goals and commitments | Reopen them if a supporting assumption fails. |
| Imaginative | Branches from a common starting point | Compare alternatives and discard temporary detail when safe. |
| Exact evidence | Claims, versions, assumptions, proofs and witnesses | Preserve old evidence and update its applicability. |

Several roles can share one physical store. One episode can teach a skill, change a preference and invalidate an assumption.

**Feelings are candidates for directing thought.** Surprise could mean a prediction failed. Doubt could reflect disagreement among plausible explanations. Curiosity could prioritise an action expected to resolve an important uncertainty. Satisfaction could record progress toward a goal. Measure whether each signal improves decisions at equal cost. Unpredictable noise can be endlessly surprising. Count what we learned and whether that learning changed a useful decision.

**Taste depends on whose consequences matter.** Present two designs that meet the hard requirements. Learn from user choices, reasons and later outcomes, retaining disagreement between teams. Compare with simple shortcuts such as always picking shorter code. Test cases where the same person changes preference when maintenance cost, latency or risk changes. Do not silently average incompatible preferences.

**Continuous development.** Let the teacher find situations in which predictions disagree, the student attempt a solution and the judge seek a witness against it. Dreaming can generate candidate experiences cheaply. Replay selected cases against independent evidence. Measure the next round on unseen projects, preserve older skills, and compare with random practice and a frozen judge. The [earlier Forma loop](02-evidence.md) makes these controls especially important. A new skill should improve results after the cost of practice is counted.

Research basis. [Complementary learning systems](https://pubmed.ncbi.nlm.nih.gov/27315762/) motivates fast episode storage and slower generalisation. [Emotion and decision-making](https://www.hks.harvard.edu/publications/how-do-emotions-affect-decision-making) informs the analogy. [Curiosity through prediction error](https://arxiv.org/abs/1705.05363), [preference learning](https://arxiv.org/abs/1706.03741), [DreamerV3](https://arxiv.org/abs/2301.04104) and [DreamCoder](https://arxiv.org/abs/2006.08381) demonstrate parts of the process in other settings. They do not establish human-like feelings or sustained self-improvement on real software.

## 4. How can one representation carry imagination, exactness, feeling and uncertainty?

**Use the same subject across regions. Preserve why each region believes something.** Separate the contents of a thought from its origin, the world or version it applies to, and the evidence it depends on. These distinctions are requirements for a first experiment. They need not become a fixed catalogue of concepts.

| Perspective on the same pair | What could enter shared memory | Permitted consequence |
|---|---|---|
| Observation | 480 matching recorded outputs | Consider a common pattern. |
| Imagination | A possible difference on an empty field | Request a check. |
| Observation | Empty input gave different outputs | Reject equivalence over all strings for those versions. |
| Intent | A particular caller must preserve empty fields | Investigate what each result does downstream. |
| Taste | A team prefers fewer exceptional cases | Rank acceptable options for that team. |
| Proof | An independently checked argument under an explicit input restriction | Reuse inside that restriction while its assumptions hold. |

Only the two observations above come from our new analysis. The intent, imagined event, taste and proof are examples of what we want to support.

One number cannot express all these distinctions. We can be certain about a recorded result, uncertain about its cause and divided over whether it is desirable. Multiple simulations derived from one model can share the same error. Retain their common origin so repetition does not become independent confirmation.

**Three candidate designs to test.**

| Design | Strength | Most revealing failure |
|---|---|---|
| Learned vectors alone | Efficient association across unfamiliar inputs | Loses a rare distinction when summarising. |
| Exact event records and links | Inspectable history and precise revision | Needs hand-written categories to recognise a new shared idea. |
| Linked records with learned summaries | Can retrieve similar episodes and check exact distinctions | Links become stale or the learner contributes nothing beyond the index. |

I would test the third against the first two. Keep source records available to every candidate during evaluation and charge for rereading them. A fair comparison must expose how much each system can discover for itself.

[W3C PROV](https://www.w3.org/TR/prov-dm/) offers established ways to describe derivation, revision and source. [AlphaGeometry](https://www.nature.com/articles/s41586-023-06747-5) demonstrates a division of labour between learned proposals and symbolic deduction in a specific domain. Its language model and geometry rules are not a blueprint for Forma.

## 5. How could millions of concepts interact efficiently?

**Keep the whole project addressable. Activate details selectively.** Capacity, speed of access and how much can be used in one decision are different. We have no defensible conversion from human working memory to bytes.

A million 128-component summaries at two bytes per component occupy 256 MB. A single dense array of pairwise scores at two bytes each would occupy 2 TB. Computing all pairs would require a trillion scores per round even if we avoided storing them together. These are illustrative arithmetic estimates, not measured model requirements.

Our [local probe](05-measurements.md) used 68 MB for eight links per item and a reverse index at one million items. It found direct dependents quickly. The most widely connected example still reached 999,998 other entries indirectly. A complete project view cannot guarantee cheap updates to global assumptions.

I would investigate five machine advantages.

1. **Branching.** Share an exact snapshot. Different workers record only their changes. Compare alternatives from identical starting conditions.
2. **Intervention.** Replay a request while varying one factor such as event order. Compare predicted and actual consequences.
3. **Independent checks.** Run several checks in parallel and retain concrete counterexamples. A vote cannot overrule a valid witness.
4. **Selective revision.** Index explicit dependencies in both directions. Use learned similarity to suggest additional consequences. Where dependencies may be hidden, expand the check or leave the answer open. Stop propagation only when the relevant guarantee still holds.
5. **Several resolutions.** Keep small project summaries active. Fetch detailed evidence where needed. A broad change may require broad work. Concurrent proposals must be checked against the same project version and against each other before acceptance.

[Large-scale similarity search](https://arxiv.org/abs/1702.08734) supports candidate retrieval. [Differential dataflow](https://www.microsoft.com/en-us/research/publication/differential-dataflow/) shows how to reuse previous computation under changes. Neither establishes that the required dependencies can be learned reliably. We have no measured end-to-end speedup over an LLM.

## What to do next

**First ask if the system can discover which difference matters.** A design that merely stores the empty-string exception has solved the wrong problem.

Use real callers with different consequences. Give the learner the same initial observations, access to the caller, a small action budget and a way to ask for a decision when the intent is ambiguous. Withhold the distinguishing inputs and expected outcomes. Keep the two known capitalisation functions as demonstrations only. Split unfamiliar tests by repository and shared implementation. Audit duplicates before training.

Compare choosing a probe at random, choosing by code coverage, retrieving prior experiences and using a learned world model to predict which experiment could change the decision. Include the same learner with caller context removed and with experiences shuffled. Count solution-specific hints, all calls, time, verification cost and refusals.

Score separately whether it finds differences, predicts visible consequences, knows when more evidence is needed, retains unrelated work and improves on new projects. Require a witness or a scoped proof for a definitive claim. A confident guess earns no credit for verification. A separate preference test should compare valid alternatives and check whether choices adapt to changed priorities.

If the model finds technical differences but misses their impact, focus on understanding callers and people. If it predicts impact but chooses poor experiments, focus on attention. If memory helps only on near duplicates, work on abstraction before scaling. We have enough evidence to choose this question. We do not yet have evidence to select a final architecture.
