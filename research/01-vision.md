# What we want Forma to become

We want a specialised intelligence for software engineering, with enough world knowledge to understand why software exists. It should take a request in ordinary language, keep the full project available, reason about concepts and consequences, and express the result as code at the end. Our ambition is better work in much less time than a strong coding LLM. We have no measured advantage yet.

## One shared representation

A region concerned with taste should be able to examine the same decision as a region concerned with verification. They can draw different conclusions. A preference can justify exploring an alternative. It cannot certify that a promise holds.

A concept takes meaning from relationships, purposes, experiences, trade-offs, alternatives, constraints, consequences and evidence. Consider a cache. Its value depends on how often data changes, which readers need fresh values, how much work it saves, and what the team has struggled to maintain. New experience should be able to change that judgement while preserving the reasoning behind an earlier choice.

We want real and imagined episodes expressed in the same form. Their origin, circumstances and reliability must survive comparison, compression and recall. A simulation may give an excellent reason to run a test. It cannot establish that the event happened in production.

## Learning new ways to think

**Agreed direction, 12 December 2026.** Forma should maintain one evolving model of the world, including itself. It can branch from that model to imagine a change, challenge an explanation or try an entirely new way of representing a concept. Several competing explanations can remain open at once.

Forma should be able to invent and revise the dimensions it uses to reason. Those dimensions may have no name or direct translation in human language. We want the freedom to discover a more efficient internal form while keeping regions able to share discoveries. We have yet to demonstrate this ability.

**Proposed design.** Keep a common way to refer to events, versions, assumptions and evidence. Allow the learned encoding to change. When trying a new representation, keep the old one available for comparison. Check whether memories can still be recovered, imagined and observed events stay distinct, and another region can use the discovery.

**Proposed test.** Let Forma develop a representation on one set of projects. Freeze it and test on unfamiliar projects against the previous representation and an equally sized model given the same practice and compute. Ask whether it predicts a downstream consequence previously missed or reaches the same verified decision with less work. Include the cost of learning, conversion and retrieval. Remove the new representation and repeat. A mere change of coordinates or a larger vector earns no credit on its own.

## Different responsibilities, shared understanding

| Family | What we want it to contribute |
|---|---|
| Understanding | Read intent, connect the project to the outside world and notice ambiguity. |
| Reasoning | Follow causes, form abstractions, predict consequences and check obligations. |
| Creativity | Draw analogies, imagine alternatives, discover algorithms and invent architectures. |
| Judgement | Develop taste for consistency and recognise trade-offs specific to a user or project. |
| Attention | Decide where to zoom, which work can proceed together, and how to spend a time budget. |
| Reflection | Detect uncertainty, diagnose mistakes and improve how the system learns. |

These are roles. The number of regions, their boundaries and their physical implementation remain open.

## Memory at different scales

- **Working and project memory** hold the active decision and a coarse view of the entire project. Many regions can zoom into different details in parallel. Exact dependencies remain traceable. A local change should require work proportional to its consequences wherever possible.
- **Semantic, associative and procedural memory** connect facts, analogies and learned ways of acting across projects and languages.
- **Episodic and emotional memory** retain what happened, the consequences, and how those consequences shaped preferences.
- **Prospective and imaginative memory** keep unfinished commitments and alternative futures available without confusing them with completed work.
- **Exact memory** preserves claims, assumptions, proofs and counterexamples so a summary can be challenged.

These roles can overlap. We have made no decision to implement ten stores. Time, memory use, parallel conflicts and the cost of keeping a whole project current all need measurement.

## Continuous development

During a task, several regions should be able to reason at once, from broad architecture toward exact behaviour. A failed detail can reopen a larger decision. Between requests, we want room for exploration, reflection, dreaming, criticism, practice and consolidation. Continuous development is a design goal. No background process has been started.

We use feelings as a working model for learned signals. Curiosity could direct exploration, surprise could trigger revision, doubt could invite a check, discomfort could expose inconsistency, boredom could discourage repetition, and satisfaction could reinforce a successful choice. We want to learn which of these help. A fixed list of rewards could bake our own taste into the result.

The teacher looks for gaps. The student experiments. The judge challenges the results. All three may learn, with independent checks to catch shared mistakes. A thought can change immediately, an episode can become a memory, and repeated experience can change a skill. Changes to the learning mechanism itself are a separate future question.

## What counts as a success

A real test should cover migrations, feature work and bug fixes on unfamiliar projects. Preserve intended behaviour, expose contradictions between the original and the request, and let the user settle material ambiguities. Keep evidence for any intended difference. A proof only covers its stated assumptions. If evidence runs out, say what remains unknown. Preserve the ability to undo changes.

We want stable behaviour as projects grow and a visible time limit. Compare end-to-end time, compute, correct completions, regressions, unresolved cases and user preferences. A system that refuses every difficult task can have zero observed errors and still be useless.

## Our rule against shortcuts

We can supply a way to observe, remember, compare and check. If a person writes the split, a sorting strategy, a task-specific scoring rule or the correct answer, credit that work to the person. If a verifier reveals the solution, measure what remains for the learner. Test any new general mechanism across unrelated cases with it removed as a control. Keep the whole system under evaluation.

Open decisions include the smallest unit of thought, how it learns, how it stays identifiable across contexts, the allowed role of existing language models at the input boundary, and what evidence can change a durable belief.
