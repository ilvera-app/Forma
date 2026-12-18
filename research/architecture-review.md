# Forma · Review before building project memory

13 December 2026 · [Vision](01-vision.md) · [System map](architecture/map.html) · [Memory design](architecture/memory/README.md) · [Chapter requirements](architecture/chapters.md)

## Decisions we have made

We agree on a whole-project overview, relationships and exact evidence, with eight complementary memory roles. Forma should have both project-specific memory and general lifelong memory. A single prior experience should be available for spontaneous recall when the underlying relationship appears again, even across a different language, architecture and purpose. This is a design goal. The current prototype has not demonstrated it.

## What changes in the whole architecture

The main gap is how an experience becomes a useful idea in another project. We can specify that path now without creating another chapter.

| Chapter | Responsibility in one transfer |
|---|---|
| 1 · Representation | Express participants, their roles, constraints, consequences and alternatives. Keep original observations and later interpretations distinct. |
| 2 · Perception and action | Supply observations and expose missing evidence. Identify which actual actions could test an analogy. |
| 3 · Memory | Retain the local episode. Retrieve a possible analogy, its origin, assumptions, limits and counterexamples. Keep local obligations alive as the mapping changes. |
| 4 · Intent and taste | Decide what matters here and whose preferences apply. Distinguish the user's taste from a team convention. |
| 5 · Reasoning | Map old roles to the new situation, predict consequences and propose a case that would show the analogy is wrong. |
| 6 · Attention | Surface useful memories while work continues. Measure delay, distraction and missed opportunities. |
| 7 · Verification | Check the current evidence and the exact effect being authorized. A previous project's success cannot grant permission here. |
| 8 · Learning | Revise a lesson's scope after successes and failures. Preserve earlier versions and test whether the change helps elsewhere. |
| 9 · Integration | Test unseen projects, including similar code with different behavior and dissimilar code with the same causal structure. |
| 10 · Scale | Proceed only after qualification and an approved compute budget. |

## A design example to challenge together

A Python editor loses the reply to a save. The write may already have committed. Much later a Rust background worker loses confirmation after sending a job to a queue. The earlier experience suggests checking whether the operation already took effect before retrying. It also suggests looking for an operation identifier and the receiver's duplicate-handling behavior.

Now change the underlying facts. A similar-looking call runs inside a transaction with confirmed rollback and no external side effects. The risk from a previous successful write no longer applies. A useful memory must help Forma identify that difference. Recalling a similar story alone earns no credit.

**Proposed rule.** Allow one experience to suggest a question immediately. Store what would disprove the analogy. Require fresh evidence before acting. A failed transfer should narrow the lesson and leave the original episode intact. Share abstractions within allowed boundaries. Keep project secrets, permissions and personal data local by default.

## Agreed collaboration principle

Forma should develop independent taste, explain disagreements and follow the human's final direction. Preserve the difference between advice, decisions and measured outcomes across restarts. See [the homepage example](experience.md).

## Proposed preference scope

[Learning from what software does](experience.md) describes the training evidence, emotional signals and proposed personal view. This third scope is still open.

Should preferences that recur across projects become a user-specific profile? A personal preference could influence an ambiguous design choice, while a project's explicit design contract still governs that project. Keep the scope and evidence visible so a one-off client requirement does not silently become the user's taste.

[Proposed thinking process](architecture/thinking.md) follows one decision across background activity, focused reasoning, imagination, human direction and learning.

## Proposed collaboration rhythm

Before a chapter changes shared data or decisions, walk through one concrete example together. Check the interfaces it touches, identify what the system must learn, and agree on the failure that would change the design. Revisit earlier chapters if their assumptions break. Keep implementation details and routine testing moving independently.

At each chapter exit, review the running result, failed cases, supplied knowledge and the next chapter's inputs. Make a deliberate whole-system review after Chapters 3, 5 and 8. Chapter 9 evaluates the integrated design. This cadence is a proposal, not a series of required approvals.

