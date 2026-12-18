# One small relation, two ways to reason

14 December 2026 · [Protocol](protocol.md)

An experiment sets $n$ binary inputs $x_1,\ldots,x_n$. Observe a vector $y$ of differences from a trusted baseline. The location and function of each channel are unknown. Symbols for names, paths, clock values, generated code and source-system identities do not enter the learner. Suppose each $y_j$ depends on at most two of the controls through an arbitrary fixed Boolean function. Record this as a testable restriction. It excludes many real outputs, including checksums of the whole event.

## Shared intervention design

In a comparison with the unchanged baseline, $y_j(0)=0$. There is one constant function, $n$ unary functions, and five genuine two-variable truth tables per unordered pair. This follows by enumerating the three remaining truth bits after the baseline and removing the constant and the two unary maps from the eight possibilities. Thus there are $1+n+5{n\choose 2}$ distinct functions. The count comes from the chosen sparsity bound. No vocabulary of software relationships is supplied.

An intervention tests all channels at once. Choose probes to separate the functions before observing **any** responses. The codeword of a candidate function is its vector of bits on these probes. Two functions do not need independent experiment sets. A fixed signed response matrix is sufficient if every pair of columns of the function code differs on at least four probes. By the distance argument this identifies every in-class channel in the presence of one wrong bit and one known missing bit. The fitted relationship is a set of input positions and a truth table. Value lookup and explanation use the same object. The design is heuristic. The minimum separation of the resulting code can be checked exactly.

Fitting a channel compares answers to the local family, costing quadratic work in the number of possible participants for this fixed degree. One response rule may be reused at many project stages. A match alone does not establish that the real software belongs to this family. For example, alter the output at one never-probed input only. Any in-class fit can be made wrong in this way. Preserve unsupported and contradicted channels and measure the resulting blind spots.

## Inverting the same learned relation

Suppose a learned channel on $x_a,x_b$ is observed to be $u$. For each of the four local configurations $(r,s)$ that **would not** give $u$, the real input must satisfy $(x_a\ne r)\lor(x_b\ne s)$. A unary relation gives a unit clause. A contradictory constant refutes the evidence. Every measured channel contributes clauses with at most two literals. Their conjunction is a 2-SAT problem, even for nonlinear two-input responses. Unknown responses contribute nothing.

Each clause $p\lor q$ gives two implications, $\neg p\to q$ and $\neg q\to p$. Take their transitive closure. A path from a literal to its complement and back is a contradiction. Otherwise $p$ is forced exactly when $\neg p$ reaches $p$. One direction follows by implication. For the other, add the assumption $\neg p$. A new contradiction in a formerly satisfiable implication graph would require a cycle using the new edge $p\to\neg p$, hence a pre-existing path $\neg p\to p$. If neither direction is forced, keep both possible. A true input can be identified while its neighbor remains unresolved. Do not equate “unknown” with “false”.

If at most one observed channel can be false, solve the problem after omitting each single channel, retaining all satisfiable outcomes including the clean one. Keep only the conclusions shared by **all** remaining possibilities. Correlated errors, a bad baseline, input aliasing and unknown higher-order dependencies violate assumptions. The domain of the claim must travel with the result.

The fit never sees a simultaneous hidden input assignment for the inverse operation. The inference cost can scale with the number of candidate relations and clauses. Full enumeration of the control space is restricted to testing the small finite worlds and to an independent grader. No manual translation maps predeclared channels to answers in the second task.
