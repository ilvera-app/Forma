# Forma 1 · What is a thought?

**Architecture proposal 0.1 · Chapter 1 · 12 December 2026**  
[Whole system and interactive history](map.html) · [Build inventory and chapters](../12-architecture.md) · [Original vision](../01-vision.md)

**Chapter 1 prototype passed its scoped tests.** [Stress results](foundation/report.html) | [Implementation and limits](foundation/README.md) | [Quality requirements for all ten chapters](chapters.md)

**A thought is a proposed change to Forma's current understanding or focus.** It can introduce a possible cause, bind a participant to a role, reveal an uncertainty, imagine an action, change what matters or challenge a prior decision. Each proposal points to a particular situation. Other processes can develop it, dispute it or leave it unresolved.

The design starts with a distinction. Something happened in the world. Forma has evidence about it. Forma also has an interpretation of that evidence. Each has a different identity. A timeout is a real observation even if Forma's first explanation turns out wrong.

## 1 · The whole intelligence

    Person, project, running software, surrounding world, Forma's own actions
                           ↓ observations and feedback
    Perception → shared history and project index ↔ memory and retrieval
                              ↕
                    Active model of the situation
             competing explanations, goals, open questions
                  ↙               ↓                  ↘
       intent and taste    imagination and design    prediction and self-model
                  ↘               ↓                  ↙
                   Attention chooses the next work
                  inspect · ask · simulate · propose
                              ↓
                  Check obligations and permission
                 ↙ unresolved              supported ↘
        reopen the question                  act or communicate
                                                    ↓
                                         capture actual effects

    Reflection can revisit any episode. A teacher locates a gap, a student
    tries a change, and an independent judge checks its scope and cost.
    Accepted learning becomes a new version. Earlier versions remain available.

These are responsibilities that can operate concurrently. Each reads a consistent snapshot and proposes changes through the same interface. The diagram shows one pass. Attention can redirect any stage. It allocates work and cannot grant authority. The model can also wait, ask the person or stop with an unresolved claim.

| Responsibility | Reads | Contributes to the same situation |
|---|---|---|
| Perception and interaction | Request, source tree, UI, runtime, external facts | Anchored observations and candidate meanings. Language and code enter and leave here. |
| Intent and commitments | Request, user corrections, prior promises | Possible goals, beneficiaries, conflicts, obligations and scope. Surface material ambiguity. |
| World reasoning and creativity | Entities, history, causal hypotheses and skills | New relationships, alternate assignments, possible interventions, predicted changes to code, people and state. |
| Taste and internal signals | Choices, reasons, expectations, outcomes | Contextual preferences, uncertainty and priorities for exploration. A strong preference cannot discharge a mandatory obligation. |
| Attention and working memory | Current utility, unresolved dependencies, cost estimates | A small active set, competing next questions, detail requests and parallel work assignments. |
| Verification and action | Proposed edit, exact evidence, rules, authority | A scoped result, a counterexample or an explicit unknown. Action adapters execute only the authorized change and report the result separately. |
| Self-model and development | Predictions versus outcomes, costs, failures, skill versions | Estimates of personal reliability, requests for help, practice goals and candidate encoder or skill revisions. |

## 2 · What is shared, and what can evolve?

**One logical world with many possible histories.** Software, people, physical constraints and Forma itself can all be participants. Store only knowledge that can influence engineering, including its scope, source and uncertainty. The same document can be relevant to persistence, collaboration, latency and design taste.

| Object | Meaning | Example |
|---|---|---|
| Referent | Something we can point at again, even if its properties change | The user's draft, a person, a function, a machine, Forma's current solver |
| Event | A transition or observation with before and after references where known | A request was sent. The client timed out. |
| Relationship | A hypothesis connecting participants in specific roles, valid under conditions | Request R may have written version V of draft D. |
| Claim | A question or answer about a situation, with support and possible objections | Did R commit before the timeout? |
| Concept | An evolving family of useful distinctions across histories | Saving includes durability, visibility, ownership, failure modes, expectation and cost. |
| View | A versioned, possibly lossy encoding for some questions | A latent summary of the project's save paths |
| Thought | A candidate update to the active model or allocation of attention | Keep both histories alive and inspect the receipt before retrying. |
| Commitment | A decision or promise with an owner, deadline and required support | Display a confirmed status only when its required conditions hold. |

A role means how a participant contributes to this particular relationship. A person can be both author and reviewer. An event can participate in several concepts. An unresolved binding can carry alternative participants or an unknown value. Keep alternatives correlated. If two people could have written a document, do not silently combine the authorship from one history with the receipt from another.

**Stable identity does not require perfect identification.** Give each observation a permanent reference. A claim that two references denote the same entity is itself revisable. If a function is renamed, split or merged, retain the original versions and record candidate continuity links. Never overwrite the evidence to make the latest interpretation look inevitable.

### Minimum shared information

| Preserve across encodings | Allow the learner to change |
|---|---|
| Identity, revision, causal parents and branch ancestry | Embeddings, similarity, grouping, latent dimension count |
| Origin, observer, method, assumptions, time and scope | Which relationships and participants seem relevant |
| Explicit dependencies and links to recoverable evidence | Attention, predictive models, abstractions and retrieval strategies |
| Goal owner, hard constraints, authority and outstanding promises | Preferences, likely intent, predicted costs and alternative designs |
| Which model or check produced an answer and what it covers | Internal operations, skills, compression and planning methods |

A stable interface can carry an opaque learned value by reference. Its reader needs the producer version, the inputs it depends on, the allowed questions and a way to challenge the result. A new representation may start out useful to only one process. It earns broader use when another process benefits on fresh work without an answer supplied by a person.

## 3 · The proposed machine representation

Use a **versioned graph with relationships that can connect several participants**, an exact event history and learned numerical views. These are three access patterns over the same identities. Do not copy all of the world's facts into every region. A graph can express a known dependency. The learner still has to discover dependencies we did not supply.

    Ref       = (object_id, revision)
    Context   = (snapshot, branch, causal_parents, scope, model_revision)
    Relation  = (relation_ref, [(role_ref, participant_ref or alternatives)], conditions)
    Evidence  = (origin, observer, artifact_ref, method, assumptions, coverage)
    View      = (encoder_ref, input_refs, payload_ref, supported_queries, uncertainty)
    Thought   = (context, focus_refs, operation, proposed_delta, dependencies,
                 support_refs, objections, expected_effects, estimated_cost)
    Decision  = (goal_refs, alternatives, chosen_action, required_claims,
                 authority, review_conditions, status)

The field names are for us. A runtime can use integer handles, compact typed records, sparse links and tensor blocks. Language is one possible payload at the boundary. Thoughts do not require a sentence. A thought may update attention alone or propose a change to any object above. For an imaginative thought, references may be hypothetical and the branch must say so. A novel idea may have no supporting evidence yet.

**Two levels of activity.** Most internal computation should be temporary. Numerical activity can evolve across many parallel operations without writing a permanent record for every activation. Retain the anchors needed to reconstruct a consequential claim, a commitment, a prediction used for learning or an experiment. A working hypothesis crosses into durable history as a record that it was proposed. Its truth remains a separate question.

### A candidate numerical core

For each active reference i, keep a learned state hᵢ. For each relation r, its state includes an ordered set of role bindings and uncertainty over alternatives. A possible first implementation is a recurrent graph model. This choice is open.

    zᵣ = Fθ(relation features, {(role embedding, hᵢ, binding weight)}, context)
    hᵢ′ = Uθ(hᵢ, aggregate of role-specific messages from incident relations)
    b′ = revise(b, new observation, observation model, remaining alternatives)
    Δ = propose(active states, goals, b′, unresolved obligations, available budget)

F and U are learned functions. Treat incompatible hypotheses as separate branches or joint samples before aggregation. Keep explicit room for an unmodeled cause. A soft average of two incompatible stories is not itself a third observed story. Keep truth status outside the vector. The update can produce many candidate thoughts in parallel, including suggestions to invent a new relation or representation. This is a proposed mathematical interface. The earlier prototypes do not train these functions together.

For a proposed action a, predict a distribution over effects under the current assumptions. Use preferences to rank permissible actions. For an investigation q, estimate the expected reduction in decision loss across relevant goals after seeing its answer, minus its time, compute and interruption costs. A question can be worthwhile even if it leaves the most likely story unchanged. A cheaper question may eliminate the only dangerous alternative.

A useful invariant from the [compression study](../08-changing-representations.md) is that if two histories map to the same summary and require different answers, no reader of that summary can always be correct. Retrieve a distinguishing observation, refine the representation or leave the answer open. If the distinction was never recorded, computation alone cannot recover it reliably.

## 4 · Keeping the parts compatible

**One history, different questions.** The active set is working memory. An overview and dependency index keep the entire project addressable. Episodic memory retrieves particular histories. Semantic and associative memory connect recurring structures. Procedural memory retrieves executable skills. Preferences retain choices, reasons and consequences. Prospective memory tracks obligations. Imagination uses isolated branches sharing their parent. Exact memory retains artifacts, checks and counterexamples. These need not be separate databases.

**Provenance and validity are separate dimensions.** An observation records what an instrument reported. A prediction describes what might follow. A simulated run is evidence of that simulation. A proof establishes a precise proposition under assumptions. A person's feedback is evidence of their reaction in a context. Each can be current, superseded or disputed independently. An unreliable observation can be challenged without deleting it. A million replays of a story still share one origin.

**Feelings are learned signals with consequences.** Surprise measures a missed expectation. Doubt estimates the chance that the current method is unreliable. Curiosity estimates the value of discovering something. Discomfort can indicate a mismatch between the current design and a learned preference. Satisfaction can reinforce a strategy after its effects arrive. Keep these signals distinct and scoped to the person, task or model. They may change what Forma explores or likes. Their usefulness and learning rules remain untested. This is a functional proposal, with no claim of subjective experience.

**Parallel work.** Workers read a snapshot and return deltas with the versions they read. Independent updates can merge. Competing hypotheses can both survive. Conflicting writes require reconciliation. A stale dependency reopens affected decisions, including indirect consumers. If dependency coverage is uncertain, broaden the check. A missing edge is a reason for caution. Preserve earlier versions so the history remains explainable.

**Development between tasks.** A teacher selects gaps from real misses. A student branches into imagined cases, changes a skill or invents a view. An independent judge tests it against fresh evidence and old skills under a budget. Commit a reversible version only if it earns its cost without breaking required invariants. Learning a local belief, promoting a reusable skill and changing the learning system itself require progressively broader evaluation. Background activity is a design goal. No ongoing process is running.

## 5 · Trace a decision in both directions

[Walk through the example](map.html). This is an authored design test. Earlier [save experiments](../checkpoint-10/shared/README.md) supplied the setup. The events below illustrate the proposed representation, not a trace of a trained engineer.

| Step | Update to the shared situation | Consequence |
|---|---|---|
| 1 | User A wants draft D preserved without overwriting peer edits. Request R sends revision 7. | Two obligations refer to different possible harms. |
| 2 | The client observes a timeout. | A lost request and a committed write with a lost reply remain possible. A third cause remains possible too. |
| 3 | Imagine resending R after a peer edit. Simulate a duplicate. | Raise the priority of checking the journal. Nothing establishes that a duplicate happened. |
| 4 | The person prefers quiet feedback. | Rank a small pending indicator above a modal. Preserve the uncertainty about R. |
| 5 | The server reports a receipt for R and revision 7. The current reader assumes R is unique per account. | Under that assumption the candidate claim is that revision 7 was saved. This says nothing about whether it is still the latest. A separate authority check precedes any action. |
| 6 | A review shows that the receipt reader omitted the account filter. | Reopen the link between the receipt and A. Withdraw the internal authorization for a confirmed status. Keep the receipt, timeout, goal and preference. If a message was already sent, record it and consider a correction. |
| 7 | A scoped check confirms A's revision 7 and a later revision 8 by B. | The original write succeeded. Resending could overwrite newer work. Preserve both versions and offer reconciliation. |

Backward trace at step 6. The proposed message reads the decision. The decision depends on a claim of durability for A. That claim depends on a binding between R, A and the receipt. The binding depends on the reader's scope. A failed scope check invalidates this chain only. The quiet-feedback preference never served as evidence of durability.

A single thought at step 6 might therefore be represented as follows. Identifiers are illustrative.

    context       project@12, live branch, model@3
    focus         receipt@1, request@1, account-A@1
    operation     challenge relationship
    delta         reopen binding@2, mark confirmation@1 stale
    evidence      reader-review@1
    dependencies  binding@2, reader-contract@4
    next question find account-scoped evidence for revision 7
    unaffected    timeout@1, preference@1, peer-protection@1

## 6 · Fit with what exists

| Existing work | Keep | Gap the architecture must address |
|---|---|---|
| [Version mechanics](../checkpoint-01/mechanics.py) | Read versions, branching and invalidation | Supplied dependency lists, no automatic coverage or durable distributed implementation |
| [Save histories](../checkpoint-10/shared/README.md) | Paired alternatives from one state and independent goals | Human-defined probes, objectives and simulator |
| [Attention](../checkpoint-10/shared/blind/boundaries/attention/README.md) | Selective reads with a separate stopping check | No project-wide stopping rule and no general latency win |
| [Question and repair loop](../checkpoint-10/shared/blind/boundaries/attention/questions/loop/README.md) | Proposed rule, failed prediction, counterexample, scope and repair | Formal teacher had privileged access. Most software needs other evidence. |
| [Joint test](../checkpoint-10/joint/README.md) | Keep relation and participant hypotheses available | No reliable reason to mandate a specific scheduling policy |

The prototypes currently use different identifiers, arrays, task-specific meanings and checks. A common reference and dependency interface is the first integration task. A learned model still needs to discover which pieces belong together. Wrapping existing outputs in common records would demonstrate compatibility alone.

## Active concepts

**Option for Chapter 6.** A concept could notice a change that matters to it and request work. The simplest implementation shares one scheduler. A concept stores the relationships it depends on, its last assessment and a function that can propose a new thought. It does not need a permanently running process.

For example, the account filter changes in the receipt reader. The concept of ownership can challenge the link between the receipt and A. Durability can request a scoped check. The UI can reconsider its confirmation. All three proposals point to the same event. One scheduler can merge duplicate requests. A mandatory dependency check must still withdraw stale authority even if a learned process stays silent.

1. A changed reference, unmet commitment or scheduled reflection makes a concept eligible for work.
2. The concept reads the current snapshot and proposes a question, hypothesis, objection or simulation with its dependencies and estimated cost.
3. Attention ranks proposals. Collapse repeated proposals about the same evidence and stop cycles when no new evidence arrives or the budget runs out.
4. Verification and authorization remain separate. A concept cannot turn its own suspicion into evidence or edit the live project by itself.

Start with ordinary dependency invalidation. An active concept earns its cost if it discovers a consequential missing relationship, alternative or question earlier than that baseline at equal cost. Count missed effects, unnecessary work and stale commitments. If merely following known links explains the benefit, retain the simpler mechanism. This comparison belongs in the integrated project and remains unrun.

## 7 · What is decided now?

This is a proposal for discussion. I recommend fixing identity, origin, scope, explicit uncertainty, versioned dependencies and the separation between proposing, checking and acting. Keep the number of regions, network type, dimensionality, storage engines and exact scheduler open.

**Next design work.** Trace how a real human request, project revision and runtime observation become these references, and how an internal proposal becomes a code edit or a question. That is chapter 2. Carry one history through all eight design chapters. The [roadmap](../12-architecture.md) remains the stopping rule. This document does not establish a trained common representation or close Checkpoint 10.
