# A distinction is a future experiment

14 December 2026 · [Protocol](protocol.md) · [General mathematical state](../math.md) · [Learner](latent.py) · [Execution](machine.py)

Let a deterministic source give a single terminal bit $L(w)$ for any byte string $w$. A history $x$ and another history $y$ have the same residual behavior if $L(xz)=L(yz)$ for every continuation $z$. This is an instance of the [language-learning problem studied by Angluin](https://www.sciencedirect.com/science/article/pii/0890540187900526). The equivalence is preserved by appending any one byte, because $az$ is another possible continuation. Histories with different responses to some continuation cannot occupy the same state of an exact deterministic program. When the number of equivalence classes is finite, they are the minimal states. They need no names in a human language.

The learner approximates this relation using a finite evolving list $E$ of future experiments. Start with the empty continuation, which measures what is true now. A state is a representative history in $R$ and its vector $(L(xz))_{z\in E}$. Close this table under every byte. When the successor of a representative has a new vector, retain that history as a new state. Otherwise provisionally direct the transition to the state with the same vector. The learner never merges two histories after finding a distinguishing experiment. A compact representation can use small integers for the states while the decision history retains the access words and distinguishing contexts.

## How a counterexample invents a coordinate

Take a disagreement $w$ between the current program $H$ and the real source. Let $r_i$ be the representative reached by $H$ after $i$ symbols, with $r_0$ empty. Consider the sequence of source replies

$$ b_i=L(r_i w_{i:}). $$

The first is $L(w)$ and the last is $H(w)$. They differ. Compare the endpoints of two subintervals to find adjacent different bits by bisection. No monotonicity of the intervening bits is assumed. The actual history $r_i w_i$ and its merged representative $r_{i+1}$ therefore respond differently to $w_{i+1:}$. Add that suffix as a new coordinate. It was missing since those histories previously had identical vectors. Closing the table again must add at least one state. This is a form of [active counterexample analysis](https://proceedings.mlr.press/v34/isberner14a.html).

**Consequence.** Every new state is provably distinguishable from every other one by a recorded witness. With a deterministic target of $n$ states, there can be at most $n-1$ successful splits after the first state. A complete equivalence teacher and sufficient budget force termination with the correct behavior. Without that teacher the probe generator can fail to find any disagreement. No success on finitely many unrelated queries rules out a difference on one new word. The counterexample search, its budget, a controlled rare exception and the separately assisted path are part of the evidence.

## What makes the final comparison stronger than sampling

The checker traverses the actual implementation by its public state facility. It begins at the initial state, records the terminal outcome and all 256 successors for each newly reached state, and treats a decoding error as terminal rejection. Histories are replayed from the start. The implementation and state restoration are trusted only in the recorded environment. If the reported state is incomplete or future behavior depends on unrecorded information, the mathematical implication below need not apply.

Given a closed finite graph, the checker proposes a smaller quotient $Q$ and labels $f$ for every raw state. A separate check verifies that $f$ maps the start to the start, every state and its image give the same terminal bit, and $f(\delta(x,a))=\delta_Q(f(x),a)$ for every edge. Induction on word length gives equal behavior for **every** finite stream in this graph. Next, traverse pairs of states in $Q$ and the learned program, starting at their respective initial states. A different terminal bit gives a concrete failing input. Otherwise equal outcomes and successor closure prove the same invariant for every word. Breadth-first exploration yields a shortest disagreement. A separate traversal compares existence of a disagreement without using the same queue or parent map.

## Transfer without a second vocabulary

- A prefix can be completed if some accepting state is reachable. Compute shortest distances by backward traversal from every accepting state. A path decreasing the distance by one at each step provides a shortest witness. Choose the smallest byte on tied distances. An unreachable state needs an earlier change. The empty suffix means the prefix was already complete. An independent distance recurrence verifies these distinctions and the byte choices on the reference graph. On equivalence, equality of all future continuations transfers the result to every prefix.
- Comparing the two programs from different versions gives a shortest change of behavior by the same product search. The difference is an observation to investigate. The algorithm cannot decide which behavior a human meant.
- A whole region can be stored by the transformations it performs on entry states. Concatenation is composition, an associative operation. An edit need invalidate only the path of its affected summaries under a fixed transition system. A new transition system requires a separate validity check. Scopes, source identity and intent stay outside the state numbers.

This representation is learned for one observable bit. It cannot reconstruct decoded text, distinguish causes with identical continuation behavior, or decide unrelated software questions. Retain the original bytes and versioned environment. A new question can require a strictly finer equivalence.
