# Can the teacher anticipate transfer?

14 December 2026 · [First rejection](practice-dev.md) · [Earlier selection and safeguards](practice.md) · [Model](math.md)

Disagreement about one question may be irreducible. What matters for teaching is how changing a shared internal representation might affect future decisions. Test a new, prospective schedule. Keep the original student results and release rule. No official test grade may be used for selection. This is a separate development response to the first trial. The approaches are related to [prediction-oriented acquisition](https://proceedings.mlr.press/v206/bickfordsmith23a.html), [gradient-based selection](https://arxiv.org/abs/1906.03671) and [information-aware batches](https://proceedings.neurips.cc/paper_files/paper/2019/hash/95323660ed2124450caaac2c46b5ed90-Abstract.html). No general novelty is claimed.

## Exact curvature of an approximate space

For one question let $Y$ range over legal programs, with score $s(Y)$. Draw a fixed seeded linear projection of the parameters of the three final affine maps into 16 shared directions. Keep all earlier hidden values frozen for scoring. The derivative of the score in those directions, $e(Y)$, is a sum of the corresponding features of each contributing role, restriction and count. Consider perturbing the scores by $\theta^\top e(Y)$. The Hessian at zero of the log normalizer is exactly

$$F=\mathbb E[e(Y)e(Y)^\top]-\mathbb E[e(Y)]\mathbb E[e(Y)]^\top.$$

The first derivative is the mean. Differentiating a normalized weight gives its weight times the centered feature. No labels enter. Use the same dynamic program as the main interpreter with a different value at each cell. A cell carries log mass, mean and covariance. Independent concatenations add all three. For a mixture of states with normalized weights $a_j$, the mean is $\mu=\sum a_j\mu_j$ and covariance is $\sum a_j(V_j+(\mu_j-\mu)(\mu_j-\mu)^\top)$. Remove impossible choices before they can carry any mass. Check against enumeration, automatic differentiation, direct weight perturbations and invalid inputs. Use exact legal distributions at the frozen model parameters, up to numerical precision. The 16 directions, shallow perturbation and use of local curvature to predict learning are substantial approximations.

## Batch acquisition

Reuse the [same five predecessors](practice.md), costs, labels, 3,072 groups of ten, 1,024 replay cases and training procedure. For the teacher only, use the unlabelled observations in 3,450 reserve questions from other training tables outside the candidate groups to estimate $W$, the mean curvature of future questions. They need not be from tables distinct from the candidate groups. The global normalization divides every $F$ by the mean candidate trace per dimension. Use only visible questions, schemas, cell candidates and frozen model states. The target distribution need not match future projects.

Model uncertain parameters as a local Gaussian with precision $A=I+\overline F_{\rm old}$. Approximate each new practice observation by added precision $\eta F$, with $\eta=6/3072$. Then a local surrogate for expected predictive loss is $\frac12\operatorname{tr}(W A^{-1})$. Choose in each group the example maximizing

$$\operatorname{tr}\left[ W(A^{-1}-(A+\eta F)^{-1})\right].$$

This gain is nonnegative for positive semidefinite $F,W$ and positive definite $A$ because inversion reverses positive definite order. The update is exact in this Gaussian model. It assumes the same information regardless of the actual label and is a greedy decision. No guarantee about optimization of the neural model follows. Visit groups in a fixed independent random order. Do not select by table IDs or labels. Also take the largest trace alone as a control for preferring high curvature. Log actual computation and full training cost.

## Retention and rejection

Add a comparison that spends the teacher's selection time continuing practice on the entropy choices. The first 320 steps and learning schedule are identical. Give credit for entropy selection cost already incurred. Continue at the last learning rate with the same labels up to the next complete minibatch, reporting any excess. Replay the original entropy update bit for bit through the new fitting procedure before using it. Score the same two decisions and all old comparison arms including the first teacher. Require the previous paired, retention, positive-transfer and seed conditions over the stronger alternatives for any new claim. If the second schedule fails keep the predecessor. No additional tuning on the official split. Abort this line after this prospective comparison unless the checks find an implementation error.
