# Forma 1 · Build the engineer as one system

14 December 2026 · Build decision · [Original vision](../Forma-research/01-vision.md) · [Existing standards](../Forma-research/architecture/chapters.md) · [Integrated finish line](../Forma-research/checkpoint-10/README.md)

**What counts as progress** is a new task the same engineer can finish, a mistake it can now prevent, or less work for the same verified result. A new component on its own earns no credit.

Imagine a maintainer asking for a change that fixes yesterday's failure without breaking old clients. Forma should find the right part of the project, understand the exception, consider distinct ways to implement it, measure what each would do, and keep the reason for the final choice. Tomorrow the maintainer can change the brief. The facts about yesterday's run must still be there. An experience in one language should be useful in another when the relevant consequences match.

## Decision on build order

**Build the complete loop first.** During assembly check only that the parts connect, that discarded work stays separate, and that experiments cannot alter a user's project or our evaluation. Then freeze the whole, run the serious tests, and fix failures in the shared design. Preserve all earlier scores, including the failures. The old chapters are a list of claims we must prove. They no longer dictate the order in which the software is written.

Three changes to our previous approach matter most.

1. Give the learner the **same world** for finding work, inventing solutions, predicting outcomes, evaluating experience and practicing. One proposal may be wrong in several ways at once.
2. Keep the **meaning of a decision** independent of the current numerical encoding. The model may invent a better internal coordinate without changing who asked, what was forbidden or what the machine actually did.
3. **Teach from consequences.** Train on earlier versions, changes, failures, successful executions and real preferences. A compiler can reject a broken change. It cannot say whether someone wanted it. No grading by a model pretending to be the user. No manual study work for the owner.

## How the parts depend on each other

~~~mermaid
flowchart TD
    O[Project, people, words, examples, environment] --> H[Versioned observations and commitments]
    H --> Z[Shared learned view of the current world]
    Z --> G[Possible goals and consequences]
    Z --> F[Focus, cost and uncertainty]
    Z --> T[Personal and project judgment]
    G --> I[Parallel alternative futures]
    F --> I
    T --> I
    I --> K[Independent checks and counterexamples]
    K -->|refutes or changes the question| H
    K --> V[Feasible choices, reasons and unknowns]
    T --> V
    V --> D[Human direction and scope]
    D --> S[Isolated realization, syntax last]
    S --> R[Reobserve the exact result]
    R --> H
    H --> P[Recall, reflection and practice]
    P --> L[Teacher selects, student learns, judge compares]
    L -->|qualified version or rollback| Z
~~~

There are four timescales. Within a decision, every parallel reader gets one snapshot. During a task, new observations can reopen a high-level choice. Across projects, general lessons can suggest a direction. Across learning rounds, a challenger must earn the right to replace an earlier model. Feedback becomes a new version, so circular dependencies have a clear order.

## What everything thinks in

The central object is a **possible change to a world**. It has a stable identity, participants, conditions, consequences, alternatives, a time and scope, and evidence for or against it. A goal says which consequences are required, forbidden, welcome or still unclear. A file, event, concept, feeling and decision can all refer to the same change.

| Kept exactly | Learned and allowed to change |
|---|---|
| Source bytes, identities, times, ownership, observations and their parents | Which things resemble each other across languages or projects |
| Signed obligations, alternatives, provenance, scope and unknowns | Which interpretation is plausible and which detail to inspect |
| Observed failures, counterexamples, checks and their limits | What is likely to happen, what may go wrong and what it will cost |
| Chosen direction, separate recommendation, actual response | Taste, intuition, expectations and the value of an alternative |
| Model lineage, data boundary, budget and permission | Better internal coordinates and better practice policies |

A concept is a family of experiences tied together by predictions about **what would change if we intervened**. Keep the underlying experiences addressable. A new coordinate is worthwhile if it separates situations that looked alike but required different decisions, helps another use and repays its cost. Test removal, random replacement and equal-size competition.

One trainable relation model reads sets of competing possibilities in context. Each observation channel translates between the world and these shared objects. The model can ask forward questions about consequences or rank causes against a desired consequence. A language encoder can suggest a binding. Program operators and printers express actions. The learned model chooses which relations merit exploration. Exact verification remains independently challengeable. This separation is intentional even if the learned part becomes extremely capable.

## Whole-system build

| Order | What must run together | First visible output | Depends on |
|---|---|---|---|
| 1 | Identity, evidence, project graph, exact and approximate memory | A project can be reopened at a specific version, down to an exact source span | Real source and a trusted store |
| 2 | Shared model, perception, goals and attention | A raw request ranks possible participants and obligations, including unresolved parts | 1 and historical examples |
| 3 | Imagination, plans and execution | Competing changes to behavior, their predicted results and independently measured failures | 1–2 and a bounded action language |
| 4 | Taste, emotions, personal identity and partner behavior | A recommendation with dissent, a reason to investigate, a scoped override and a preserved disagreement | 2–3 and actual feedback |
| 5 | Verification, self-knowledge, effect boundaries and undo | A checked patch or an honest hold tied to the exact source version | 1–4 and independent evidence |
| 6 | Continuing life, teacher, student and judge | A retrospective, a novel hypothesis, practice, a candidate update and a recorded accept or reject | 1–5 and a separate evaluation stream |
| 7 | One usable engineer | One command, one trace, one map. Each decision can be explained, resumed and challenged | 1–6 |
| 8 | Full evaluation and redesign | Frozen comparisons against simple controls, disconnections, stress, cost and retained failures | Running whole system |
| 9 | Independent qualification | Two unfamiliar project cohorts clearing all seven original integrated requirements together | 8 and independent evidence |
| 10 | Long training, final competition and release | Learning curves, recoverable model, independent review and a ship, revise or stop verdict | 9, approved data and compute |

Steps 1–7 are the first build. Steps 8–10 distinguish a functioning prototype from a qualified product. Code for evaluation and recovery belongs in the build. Large paid training remains deferred under the [scale agreement](../Forma-research/architecture/scale.md).

## The life of a decision

1. **Perceive.** Read the project and its links. Track the environment, earlier events and current uncertainty. Mark anything inaccessible, unparsed or omitted. Keep the broad map available when focusing on a small part.
2. **Interpret.** Preserve original language, signed commitments, observable examples and open interpretations. Distinguish an unsettled wish from a settled wish with an unknown implementation. A passing test cannot settle what the requester meant.
3. **Imagine.** Use the same state to propose competing causes and interventions. Start with coarse effects. Refine them into executable relations. A failing detail can reopen a parent decision. Expose which operations, examples and search mechanisms we supplied.
4. **Investigate.** Spend the next unit of time where evidence can change a decision. A useful question distinguishes alternatives. Include the option of stopping. Run independent work concurrently and cancel obsolete work. Never count multiple estimates from the same observation as independent witnesses.
5. **Choose as a partner.** Preserve the technically credible default. Explore a meaningful departure. Hold craft, brief fit, user preference, novelty, cost, reliability and impact on other people apart. Give the human control of feasible direction. Keep the earlier reasoning visible.
6. **Realize.** Print the chosen object into a language at the boundary. Test the actual result separately. Limit any claim to its verified domain, hardware and circumstances. Missing or conflicting evidence keeps that claim open. An isolated preview has no permission to edit a live project.
7. **Remember and reflect.** Preserve the old world, the change, counterexamples, uncertainty and outcome. Record where prediction differed from reality. Trigger bounded follow-up work when a later event affects an open goal. Revisit failures between requests without manufacturing new observations.
8. **Improve.** The teacher finds an informative failure or neglected situation. The student tries a new view or skill. A separate judge compares the candidate with the incumbent and equal-cost alternatives. Reject contamination, forgotten abilities, invalid checks or regressions. Keep rollback available. The final test must never become tomorrow's training data.

## Memory and character

One versioned history supports several retrieval paths. Working memory is the current selection. Project memory connects local conventions, decisions and obligations. Episodic memory preserves what happened. Semantic and associative memory connect related consequences. Procedural memory carries useful strategies. Emotional memory records how outcomes changed priorities. Prospective memory retains unfinished work. Imagined futures stay identifiable. Exact memory retains the evidence underneath them. General lessons can cross projects through an allowed, minimized representation. Private raw material stays scoped.

The proposed personality is persistent and revisable. A prior learned from earlier experience supplies a starting point. Multiple perspectives keep their disagreement and can update differently as outcomes arrive. Compare 1, 12 and 50 under the same evidence. Fifty is a research setting. New tasks can call for unfamiliar styles. An override has a scope and an expiry. A loud launch campaign should not become a permanent preference.

Signals include curiosity, doubt, surprise, concern, frustration, familiarity, delight, satisfaction and drive to improve. Each must have an input, a time course and a decision it can change. One signal cannot certify correctness, grant authority or silently change the goal. Measure the effect of removing each. Functional signals make no claim about subjective experience.

## What we will keep, and what must earn its place

| Prior work | Use now | Remaining test |
|---|---|---|
| [Graph and proof work](../Forma-research/architecture/foundation/README.md) | Typed change, dependence and invalidation | Discover dependencies in unfamiliar software |
| [Memory](../Forma-research/architecture/memory/README.md) and [connected runtime](../Forma-research/architecture/whole/runtime/README.md) | Preserve the earlier project, history, receipts and behavior under reopens | Unseen projects, collisions, concurrent updates, stale checks |
| [Request reader](../Forma-research/architecture/whole/ch4/intent-results.md) | Boundary proposals, provenance and doubt | Previously exposed inputs cannot certify transfer |
| [Taste experiments](../Forma-research/architecture/whole/ch4/perspectives-results.md) | Real reaction histories and preference distributions | Beat strong baselines when the brief and audience change |
| [Program concepts](../worldmodel/MODEL.md) and [induced machines](../Forma-research/architecture/whole/streams/README.md) | Behavior first, constrained realization, refutation | Useful generation beyond the supplied action space |
| [Earlier failures](../Forma-research/architecture/whole/STATUS.md) | Regression cases and rejection criteria | Do better on new data at the same cost |

## Test after assembly

Freeze code, data identities, information available at decision time, task split, budgets and comparisons before opening results. Keep development, qualification and a final external set separate. Use real changes, migrations, repairs, feature additions, presentations and their measured outcomes. Compare the full system with exact mechanisms alone, lone plans, random alternatives at the same cost, separate learners, disabled feedback, shuffled links, simple retrieval and the previous version. Count refusals, hidden wrong answers and all assistance. Recheck old evidence after edits, reorders, interruptions and rollback.

**A failed obligation is a release blocker.** The original [Chapter 4 contract](../Forma-research/architecture/intent/contract.md) stays open until it has the required evidence. Published judgments can teach and challenge the prototype. They count toward an independent gate only when they really match its conditions. Missing human evidence stays an explicit dependency. The owner has no forms to complete.

The end goal is an engineer that performs real software work better and faster than strong coding agents. Measure correct completed changes across whole unfamiliar projects per unit of time and cost. A fast proposal, a proof of one operation, or an accuracy number from a narrow study cannot establish that claim.
