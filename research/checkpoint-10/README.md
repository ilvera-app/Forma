# Checkpoint 10 · What must a shared representation make possible?

**Planning status.** [The joint experiment](joint/README.md) ends this exploratory round. [Return to the architecture plan and inventory](../12-architecture.md). The seven requirements below remain the proposed integrated finish line.

**Open design checkpoint.** The object of study is the internal representation of a software engineer acting in a changing world that includes itself. This is the question in [our vision](../01-vision.md), [the first design exercise](../03-representation.md) and [the mathematical foundation](../06-foundation.md). The finish line below is a proposal for discussion.

## The architectural bet

[Input roles and active tests](shared/blind/boundaries/attention/questions/loop/transfer/roles/README.md) shows why a rule and its possible interpretations need to stay open to challenge.

[Knowledge transfer and computation](shared/blind/boundaries/attention/questions/loop/transfer/README.md) found an advantage from matching input roles across the broad archive. The smaller verified dictionary remains inconclusive.

[Connected experiment · Can a wrong explanation teach Forma a better one?](shared/blind/boundaries/attention/questions/loop/README.md) Local explanation generation helped prediction. The gain from transferring repaired explanations to other tasks remains uncertain.

[First controlled experiment · When should Forma zoom in?](shared/README.md) We tested whether a summary can reveal its own limits and whether a recovered relationship transfers across changes.

Represent a concept through the consequences of changing something in a particular situation, together with the evidence for those consequences and what different people care about. Preserve individual experiences. Learn multiple ways to group them. The same experience can belong to a concept about correctness, a concept about a person's preferences and a concept about Forma's own blind spots.

Take a save operation. A response timeout can coexist with a committed write. The developer may care about retry safety. The user may care whether their work survived. The project may consistently show pending changes immediately. Forma may remember that it has previously mistaken an acknowledgement for a durable save. A useful concept of saving must connect all four questions. It must also permit a future distinction we did not foresee.

The common representation must let different processes refer to the same possible event, disagree about its value, trace where a belief came from, and learn a new distinction without losing old memories. We should leave the numerical encoding open. Forcing all work through a single fixed-size vector would settle an untested design question.

## A mathematical proposal to test

At time t let H contain versioned experience, including observations, interventions, intentions, commitments, preferences, imagined branches and the engineer's own actions and capabilities. Each entry has identity, origin, scope, time and dependencies. A history is partially ordered where the order of events is unknown.

    z = Eθ(H, reference, question, branch, resource budget)
    Pθ(consequences, resource use, failure | z, proposed action, assumptions)
    Vθ(consequences | person, intent, project history)

The first line is a learned view over the same experience. The second includes predictions about the outside world and Forma's own failures. The third admits several conflicting preferences. A separate evidence check returns established, refuted or unresolved for each mandatory obligation in scope. A preference can order permissible alternatives. It cannot change a proof.

Define the practical cost of compression for question q as the loss of the best decision available from the view relative to the decision available from a richer history, under the same evidence cutoff. Estimate it on later outcomes. Where the two views look identical but imply different actions, try retrieving a missing event, asking a discriminating question or changing the representation. Charge the cost of each. Preserve the old view long enough to compare and reverse the change.

The symbols describe interfaces. They do not determine the intelligence inside E, P or V. The hard research is learning those functions, their interactions and new ways to encode a concept. Internal numerical features need no human names. Language is an input and output channel. The common references are there so a new encoding can still be challenged by another process.

## Where the previous research belongs

| Earlier evidence | Implication for the shared representation | Still missing |
|---|---|---|
| [01](../checkpoint-01/README.md) and [02](../checkpoint-02/README.md) tested exact records, versioning and relationships | Keep references and evidence when a summary changes | Learn which links matter and update across a whole project |
| [03](../checkpoint-03/README.md) through [05](../checkpoint-05/README.md) found context-dependent outcomes and interactions | Model interventions in context, with intermediate consequences | Transfer across implementation, users and external systems |
| [06](../checkpoint-06/README.md) and [07](../checkpoint-07/README.md) found lost distinctions, shifts and training effects | Preserve several views, track self-limitations and price new evidence | Learn when to recover, revise, ask or decline |
| [08](../checkpoint-08/README.md) and [09](../checkpoint-09/README.md) improved question choice and rule composition | Let uncertainty direct imagination and let experience create reusable operations | Prove that a discovery changes other kinds of decisions |
| [Arithmetic subtest](arithmetic/README.md) reconstructed a missing expression | A new executable view can carry a scope and a check | Integration, cross-context reuse and relevance to a project decision |

## Proposed finish line for the representation

This checkpoint closes only when **one running system** meets all the following conditions on the same histories. Passing isolated tests cannot close it.

| Requirement | Evidence required to close | Current status |
|---|---|---|
| Common identity and different memories | Follow a real decision from initial intent through experience, imagination, delayed recall and an amended commitment. Recover each version and its evidence. Zero imagined events accepted as observed, zero known stale authorizations. | Fragments only |
| World understanding and creative alternatives | On unfamiliar feature, bug-fix and migration tasks, predict consequences for code, persistent state and a user. Generate more than one credible intervention. Change the choice when intent changes while preserving observations. | Local code effects only |
| Learned taste and internal signals | Learn from actual choices, feedback, reasons and consequences. Predict unseen preferences beyond popularity and simple project conventions. Show that removing a learned signal damages decisions. No preference overrides a mandatory check. | Open |
| Whole-project memory and attention | Keep an addressable project overview, retrieve exact details on demand, follow cross-file effects, reconcile parallel work and recover after an edit. Compare memory, latency, missed effects and stale reads with a full rebuild on increasing project sizes. | Separate mechanics only |
| Self-knowledge and continuing development | Predict when its own representation, evidence or computation is insufficient. Run reflection or imagined practice, then improve later real decisions over equal-cost practice. Retain older skills or revert the change. | Controlled demonstrations only |
| Representation invention and sharing | Discover a new useful distinction through experience. A second kind of decision must improve using that same discovery without a human-written translation. Remove it and the gain must disappear. Recover old memories after changing encoders. | Open |
| Competitive qualification | Freeze the system, costs and tasks. Compare exact records alone, learned views alone, separate specialists and the shared design on fresh owners. Require a reproducible gain in verified decisions at the same time and memory budget, or less cost at the same quality. Include learning curves, uncertainty, regrets and abstentions. | No integrated result |

For the competitive comparison, require paired 95% resampling ranges favoring the shared mechanism on the predeclared primary measure in two independent project cohorts. Report failures per task family and worst regressions. A correctness violation cannot be averaged away. Decide project sizes, latency targets and acceptable regression budgets before collecting qualification answers. This checkpoint would justify a foundation for further development. Beating strong coding LLMs remains a later end-to-end claim requiring direct comparisons.

## The next integrated experiment

Start with one real project change involving a save operation, a delayed response and a retry. The event, the stored state, what the person saw, their intended outcome and Forma's beliefs must all remain separately recoverable from the same history.

1. Give the system an incomplete view of the project and one visible symptom. Ask it to predict several possible histories and the consequences of acting in each. Let it choose where to inspect under a fixed budget.
2. Keep the software history fixed and change the goal, for example permitting offline drafts versus requiring a confirmed shared save. Separately keep intent fixed and change preference evidence. Observe which predictions and decisions change.
3. Learn one distinction from execution. Test whether that same discovery helps choose a test, revise a design and judge what can honestly be shown to the user. Track any hand-coded translation.
4. Insert an imagined failure, then a real contradictory observation and a project revision. Check the effect on obligations, preferences, confidence and unrelated decisions. Repeat after compression and after a period of reflection.
5. Freeze the mechanism and repeat on different projects and decision types. The save example is a design exercise. The learner must not be handed a save-specific concept or a list of the right questions.

**Can a distinction learned for one reason become useful for another while preserving what the system knows, what it imagines and why it cares?**

## What ran in this checkpoint

[Replay code](replay.py) and [log](replay.txt) reconnect Checkpoint 01's revision mechanism with Checkpoint 09's archived checks. The 486 attempts describe 145 distinct target-and-rule pairs. Every pair had passed 512 sampled decisions. The later solver checks proved 122 and refuted 23. An overview containing only the sample score would hide this distinction.

The worked replay uses condition 4427. The rule x₁ = 0 correctly reproduced the sample, then failed at (26, 0). After a hypothetical failure the observed branch remained unchanged. After the recorded refutation, the unrestricted decision and the choice depending on it became stale. The narrower sample result and preference remained valid. Changing the goal to replay the sample still preserved the counterexample. Both update orders agreed.

This is an engineering check of supplied links, roles and example preferences. Nothing in that replay learned taste or decided which links to create. The subsequent [shared memory study](shared/README.md) covers a controlled save protocol and archived code results. The proposed project-scale experiment and independent qualification remain open.
