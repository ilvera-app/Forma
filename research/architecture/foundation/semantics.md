# Chapter 1 · What the executable foundation means

The scope is a finite typed graph for one changing situation, including alternate branches and learned views. [Code](core.py) · [Acceptance protocol](protocol.md) · [Whole architecture proposal](../README.md)

## 1. Identity and a concept

Let G be a fixed directed acyclic graph. A node has a stable integer identity within the graph. Incoming references are ordered. Their positions express roles. Reversing the second and third arguments of a selector reverses what its condition means. A concept Cᵢ is represented in this prototype by

    Cᵢ = (identity, possible inputs, operation, parameters, current value,
          inputs actually read, revision of last change)

The type of a relationship and the roles come from the operation. Values are finite immutable scalars or nested tuples. Possible operations include logical composition, equality, selection, threshold, tuple construction, integer sum, a learned categorical view and ranking. Cycles are rejected by requiring dependencies to precede their consumers. Recurrence happens across updates. Adding new node types and arbitrary graph rewrites still requires programming.

A learned view stores a decision tree. A split requests a feature. A leaf retains a distribution over complete paired outcomes. Learning is free to change the split or grouping. The evidence graph can accept a new tree at the same model input and replay an earlier one. This is one executable form for a concept. Arbitrary latent tensors, self-designed encoders and learned causal links remain future work.

## 2. A thought and a history

A thought proposes source writes against a specific branch, revision and parent event identity. It carries a reason and a unique proposal identifier. A batch is an atomic set of disjoint writes. Internal proposals never directly replace derived conclusions. They change the premises and the graph recomputes the affected conclusions.

    snapshot = (branch, revision, ordered proposal IDs of this revision)
    thought = (base snapshot, source writes, reason, proposal ID)
    next snapshot = apply(snapshot, compatible batch)

Roots have distinct identities. Each event in the journal points to its preceding snapshot. The serialized history contains definitions, initial values and the ordered batches. A historical read replays a prefix. A fork copies the present sources, keeps its parent reference and uses a separate identity. Its event stream remains local. A hypothetical result can be true inside a branch but cannot issue a live ticket. Fork creation and historical replay are intentionally simple and can be costly.

**Trust boundary.** Input adapters and the graph author are trusted to label observations correctly. This runtime validates internal references and roles. It does not authenticate external evidence or prevent malicious callers from fabricating Python objects. Consumers use the serialized commit API under one lock. Direct field access is for single-thread diagnostics. A ticket is an internal eligibility check. It cannot authorize an external operation by itself.

## 3. Thought propagation

For each node i in the snapshot, evaluation returns (vᵢ, Rᵢ), a value and the direct references it read. The active index maps each reference to its live consumers. For a conditional, only the condition and selected alternative belong to Rᵢ. A conjunction can stop at the first false condition. If no condition is false but one remains unknown, its result is unknown.

1. Check branch identity, expected revision, parent identity and write conflicts before changing state.
2. Install source writes. Changes awaken readers. A heap selects the lowest remaining node ID. Schedule each reader at most once.
3. Re-evaluate the concept. Update the reverse index even if only its read set changed. Propagate further only when its typed value changes. Revert all provisional updates and index edits if evaluation fails.
4. Commit the batch and retain its evidence. A ticket reads the **current transitive support**, including event identities. Replacing evidence can therefore invalidate a ticket without propagating a different Boolean value all the way through the graph.

**Why skipping work can be exact.** Assume pure deterministic operations and complete read tracking. Holding every input actually read fixed preserves that execution path. By topological induction a changed value must either be a written source or be reached from a changed input on the old path. All of its parents settle before the node runs. A change of branch refreshes its read set. Descendants that only see an identical value cannot distinguish the two executions. An operation that also reads confidence, provenance, time or model state must declare that information as input. The optimization would be unsound for hidden reads. This is a reasoning argument about these operations, not a proof of the Python implementation.

## 4. Uncertainty, evidence and consequences

A Boolean unknown is represented by None. A gate accepts only literal true and rejects any graph with a path from model, preference, assumption or intent through its possible dependencies. This is conservative. A graph may still have the wrong human-written rule. A gate can only establish what its explicit premises mean.

The learned save view estimates p(z | observed fields) by empirical frequencies in a learned leaf. Each z contains five outcomes for each of four sibling actions from a common starting state. For a utility row uᵢ the ranker chooses an index maximizing the sum over z of count(z) times the dot product uᵢ·z. The action ranker and the investigation ranker read the same distribution. The latter ranks three possible failures by predicted frequency. It does not estimate full information value. Missing support in a leaf is not impossibility. No learned ranking is wired to the confirmation gate.

## 5. Boundaries of this chapter

The graph, operators, raw observations, utility choices and exact gate are supplied. Predictive grouping is learned. Dependency routing follows actual reads. A concept can wake, revise and suggest a next action. It cannot yet invent its own operators, initiate background learning or discover an omitted dependency outside the supplied graph. Those distinctions matter when evaluating the [chapter contract](../chapters.md).
