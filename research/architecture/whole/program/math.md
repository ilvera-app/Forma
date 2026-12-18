# A distribution over complete meanings with parallel role scores

[Study limits](protocol.md) · [General mathematical foundation](../math.md)

A program contains one projection with a reduction, and an unordered conjunction of field restrictions. The supplied fragment uses distinct fields for these operations. There are several possible matches between text and proposed values. Find alternatives without ever using the reference as an inference-time hint.

Let $s_{ia}$ be the score of selecting field $i$ with reduction $a$. Let $v_{ito}$ score a value candidate $t$ in field $i$ with relation $o$. Let $c_k$ score the number $k$ of restrictions. The scores come from a trainable common representation, so a change of one role may affect other scores. Give a complete legal program the sum of its local scores and count score. Its probability is proportional to the exponential of that sum. The normalizer can be computed without visiting all programs.

Set $S_i=\sum_a\exp s_{ia}$ and $F_i=\sum_{t,o}\exp v_{ito}$ for the valid alternatives. Start with two polynomials $A=1$ and $B=0$. Read each field once, replacing both polynomials simultaneously by

$$
A'=(1+uF_i)A,\qquad
B'=(1+uF_i)B+S_i A.
$$

Before a step $A$ counts partial programs with no projection and $B$ counts ones with exactly one. The exponent of $u$ counts the predicates. At each field the valid choices are skip, filter, or project if still possible. The recurrence follows by partitioning by that choice. Terms above the maximum predicate count $K$ can be discarded because the count never decreases. Thus $Z=\sum_{k=0}^K [u^k]B\exp c_k$. Compute in log space. Learning minimizes $\log Z$ minus the reference score. Differentiating gives model marginal minus target indicator for each supported choice.

With preaggregated local alternatives the count computation takes $O(KC)$ for $C$ fields, $O(K)$ forward storage, plus the latent representation, the candidate lists and the saved tensors for differentiation. A parallel tree of products is possible with a different cost. Evaluation also needs to ground text values, which may require scanning the visible records. No claim that runtime is independent of project size.

For the best program, hold one projection fixed, take each remaining field's strongest predicate, and order those maxima. For a fixed number $k$, the top $k$ distinct remaining fields are optimal by exchange. Compare the count-adjusted sums for all feasible $k$, and maximize over projections. For multiple alternatives keep the best few prefixes at each dynamic state. Further choices only see that state, so a discarded lower prefix cannot beat all retained prefixes with the same continuation. A small exhaustive check must verify scores, marginals and decoding against independent enumeration.

## Boundary

Global consistency is exact only within the stated fragment and score model. Multiple conditions on one field, correlations beyond the represented potentials, unspecified criteria, a value absent from the candidate bank and a new operator can all fall outside. High probability within this set proves none of them absent. When an answer matches on the supplied data, a counterexample on a second set of rows can refute the claim of equal programs. One successful table cannot uniquely identify intent.
