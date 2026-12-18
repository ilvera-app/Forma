# How can an intent bind many participants and operations at once?

14 December 2026 · [Protocol](protocol.md) · [Earlier program model](../program/math.md) · [Training census](references.json)

The experimental object here is a **set of referenced tables and a set of mathematical operations**. The first projection of this object is who participates. Its second projection expresses which relationships and reductions are involved. It preserves an explicit negative expression separately from the absence of an operation. It does not assign individual predicates to columns, recover literal values, represent the full expression nesting or authorize a real intervention.

Extract the table set and 22 structural flags from the training answer trees using [SQLGlot](https://github.com/tobymao/sqlglot). The flags are count, sum, mean, maximum, minimum, distinct, where, having, group by, limit, order, join, union, intersection, set difference, OR, AND, like, between, in, more than one selection and an explicit exclusion. Exclusions mark a negation, inequality or set difference in the query. A structurally different expression of the same intention may be counted wrong. Preserve that limitation. The training collection has 294 observed operation combinations and one unresolved participant, retained as unavailable. Operations can form new combinations during prediction.

## A tractable family

Given an observation $x$ with $C$ possible participants, encode words, schema names, their similarities, and numerical summaries of properties and links. Infer participant scores $s_i$ from this common observation. Relational messages run in both directions along supplied schema links. They receive no answer membership bits. Let $S$ be a nonempty participating set, $k=|S|$, and $y$ the vector of binary operations. Use a count score $c_k$ and a tree over operation flags. Select the tree from empirical mutual information on **fit labels only**. All nodes can still see the complete observation. The tree constrains statistical interactions, not the set of allowable program labels.

$$
P(S,y\mid x)=
\frac{\exp(c_k+\sum_{i\in S}s_i)}{Z}
\prod_j P_j(y_j\mid x,k,y_{\mathrm{parent}(j)}).
$$

The root has no parent. The product is normalized by summing from leaves to root. Thus $Z$ is the sum over $k$ of $\exp(c_k)$ times the degree-$k$ coefficient of $\prod_i(1+u\exp s_i)$. A recurrence using skip or include computes every coefficient in quadratic time in the number of participants. No expressible participant count is dropped. Evaluate the observed reference by looking up its own parent bits for the training loss. No true bit is supplied at prediction.

For a fixed $k$, the best participant set is the $k$ highest scores. Compute the best conditional operation set by eliminating leaves, keeping the winning assignment for each possible parent value. Then compare all counts using the full conditional log probabilities. A second traversal gives exact flag marginals by averaging each child probability over its parent's two states and then over counts. This yields an uncertainty about exclusion separately from the probability of the single most likely complete state.

This interface shares the participant count with the operation tree. Beyond that count the selected identities affect operations only through the input representation. This is a falsifiable assumption. Compare an independent model, a model with no schema edges, a from-scratch word channel and a shuffled control. Check normalization, marginal probabilities, gradients and best complete assignments by enumerating every state of small worlds. Preserve false omissions even if confidence was low. A statistical probability is distinct from a signed hard condition.
