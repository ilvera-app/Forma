# A shared latent cause for many observations

14 December 2026 · [Protocol](protocol.md) · [Earlier planning principle](../math.md) · [Collection](catalog.py)

One test provides a bit of evidence about an unknown change. Its prior failure probability is not enough. After measuring some tests, the model needs a conditional distribution over every remaining test. The answer to “which should I inspect first?” and to “where else should I expect the same failure?” should follow from one distribution. Fit a small probabilistic model on a few previous projects. No previous test name or project-specific row aligns with the next matrix.

## Coordinates learned from interventions

Let $X_{ij}=1$ if test $i$ distinguishes intervention $j$ in the archive. Collapse identical nonzero columns into classes $m$ with multiplicities. These equivalence classes are relative to the measured tests, not proofs of semantic equality of programs. Each new project has a different coordinate system. Use counts, rarity, diversity, overlap and support statistics of the bipartite graph. Preserve tests with no observed connection. Synthesize no outcome for an unobserved matrix entry. The published matrix itself is the observation. We cannot distinguish a recorded zero from a default if upstream software used that convention.

A hidden explanation $Z=(m,t)$ means a new effect might follow pattern $m$ with fidelity regime $t$. Include a background state with an empty pattern. A categorical prior $\pi_Z$ depends on learned coefficients for multiplicity, support and structural features, and a separate set of offsets for the regime. For each test let $b_i$ be a logistic background risk. For a test reached by the latent effect use

$$
p_{iZ}=b_i+(1-b_i)\sigma(a_i+\lambda_t)X_{im}.
$$

The row scores for background and the sensitivity $a_i$ depend on the observed intervention matrix. Regime offsets $\lambda_t$ span weak, moderate and strong effects. Assume conditional independence of test outcomes **given the same latent explanation**, so marginal outcomes can be correlated. The model may miss negative or higher-order interactions and untested environments. Every finite pattern of failures has positive probability. The model never guarantees that a further test will succeed.

## Prediction and fitting

For observed positives and negatives $O=\{(i,y_i)\}$ use the independent Bernoulli log likelihood $\ell(y,p)$. With no assessment labels needed during inference,

$$
Q_Z(O)\propto \pi_Z\exp\left\{\sum_{i\in O:X_{im}=1}[\ell(y_i,p_{iZ})-\ell(y_i,b_i)]\right\},
\qquad \Pr(Y_h=1\mid O)=\sum_Z Q_Z(O)p_{hZ}.
$$

A shared all-background likelihood cancels in conditioning. Apply it once when computing the training loss. Each likelihood and prediction uses sparse matrix products over the actual edges for each regime, plus the test and pattern features. Do not construct all pairs of tests or subsets of future replies. Differentiate the marginal log likelihood by averaging complete-data gradients under $Q$. Check every parameter against finite differences and a direct dense calculation on small matrices with duplicates and constants. Compare marginalization to explicit enumeration of complete reply vectors. Use full observed outcomes only on the training projects, and explicitly disclose the weighting of examples and any tuning within development.

## Choosing an inspection

Before the first hit the expected value of a set of tests $S$ is

$$ F(S)=1-\sum_Z \pi_Z\prod_{i\in S}(1-p_{iZ}). $$

The incremental value of test $h$ is the probability that all previously chosen tests pass, times its predicted failure probability after conditioning on those passes. Thus greedy coverage and Bayesian conditioning on negative outcomes are the same policy for this objective. After a positive response the very same posterior can rank witnesses to related failures. No labels are learned for the second task.

With unit costs, the marginal gains of adding one test decrease as $S$ grows, term by term. At step $j$ the best remaining test gains at least $(F(S^*)-F(S_j))/k$ for an optimum of size $k$, since the sum of the individual gains of its at most $k$ members upper-bounds their joint improvement. After $k$ steps greedy therefore achieves at least $1-(1-1/k)^k$ of the optimum **under this model**. Compare to exhaustive optimal sets at small sizes. This inequality says nothing about a misspecified model, the quality of the archive or actual wall time.

An exact diagnosis requires a separate finite claim. When the declared set of alternatives is known, maintain all columns consistent with the responses within the permitted error budget. An unseen test is forced only if it agrees in every remaining possibility. No candidate is a conflict. An outside alternative with unrestricted outcomes makes previously unseen tests unknown. A correct first forecast does not remove that alternative.
