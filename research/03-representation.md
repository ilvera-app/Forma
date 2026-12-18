# First design session · What survives a change of mind?

**Recommendation for discussion.** Start with internal representation. Decide what a thought must preserve before choosing tensors, graphs, symbolic terms or a mix. The deliverable for this session is a worked example on paper. There is no model implementation yet.

## A real starting point

The [CT22 record](02-evidence.md) gives us two searches and a witness. The alternative histories below are design exercises. They did not occur in the experiment.

| Moment | What the brain needs to distinguish | What should change |
|---|---|---|
| A search finds no difference | Tested cases and their source, distinct from an unrestricted claim | Allow a candidate for reuse. Keep the untested cases open. |
| A dream predicts 9 versus 81 | A hypothetical episode linked to the same pair | Raise a question and suggest a test. Preserve the observed history. |
| An execution actually returns 9 versus 81 | Two specific versions, exact string inputs, observed outputs and context | Reject unrestricted equivalence. Reopen decisions that required it. |
| A user says only numeric inputs count | A proposed change in scope | Keep the string witness. Reassess numeric equivalence independently. |
| A team prefers one implementation | Preference, owner, context and reasons | Rank qualifying designs. Keep the evidence for correctness unchanged. |
| A new version appears | What was learned about the old version and what can transfer | Retain history. Check which assumptions still apply. |

A subtle case matters here. A single observed counterexample defeats a universal equality claim. It cannot tell us whether 9 or 81 was intended. That requires another source of information.

## Two starting designs to compare

**A persistent concept with views.** Give the pair a stable identity. Experiences, preferences and proofs attach to it. This makes coordinated updates easy to describe. It risks silently merging things that only look alike.

**A history of experiences.** Keep episodes separate. Learn which episodes belong together and form the current concept from them. This preserves conflicting perspectives. It may make recall and consistent revision expensive.

A hybrid could keep exact episode references and a learned, revisable overview. Test what it buys before accepting its added complexity. None of these alternatives is settled.

## What our first sketch has to demonstrate

1. Show the same episode as imagined and observed. Point to the smallest difference that prevents confusing them after compression.
2. Zoom from an overview to the exact inputs, versions and assumptions. Explain what was discarded and how the exact details are recovered.
3. Let one region prefer a design while another finds a failure. Combine their discoveries in both orders. Check whether each order preserves the same constraints and evidence.
4. Trace a dependent decision and an independent one. Identify precisely which conclusions need review. Avoid reading the entire history for every small update.
5. Apply the unchanged design to a second case, such as a cache read racing with a write. Let the acceptable freshness differ by project. Record any new hand-written rule as a cost.

## How we can test it later

Freeze the shared mechanisms before revealing a new family of cases. Compare exact records alone, learned summaries alone and a combined design under the same time and memory limits. Give all designs the same observations. Keep hidden checks outside the learner. Track false claims, missed dependencies, unnecessary revisions, solved tasks, memory, latency and the effect of prior experience. Any imagined event promoted to an observed fact fails the exercise.

A successful bookkeeping test would demonstrate a useful foundation. To claim learning, the system must discover useful relationships or choices on unfamiliar projects beyond what the hand-written mechanisms already achieve.

**First question for us.** When two experiences look like the same idea, should the brain first remember them separately and learn the connection, or should it start with one shared concept and learn when to split it?
