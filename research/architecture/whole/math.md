# What the shared representation has to preserve

14 December 2026 · [Operating design](design.md) · [Earlier review](../intent/mathematics.md) · [Evidence standard](../../checkpoint-10/README.md)

This is a specification and a set of conditional results. It is not a theorem that a finite learner will understand arbitrary software. Each assumption below has a corresponding experiment or failure case. The prototype covers portions of the specification.

## State is relative to possible decisions

Write $H_t$ for the accessible evidence up to the **knowledge time** $t$. Include the exact project, goal versions, dependency graph, unconfirmed alternatives, resource state, preferences, authority, self-model and provenance. Event time can be earlier. The evidence ledger records which events are actually ordered. Let $\omega$ be a candidate explanation of the history, including unknown intentions, environment and relationships. The uncertainty over $\omega$ may include an unresolved remainder. It must not be forced into the best-known explanation.

Let $B$ be an admissible sequence or tree of inspections, counterfactual changes, checks and responses. A region can ask for

$$
T(H_t,B)=\mathcal{L}\big(Y_{1:k},C_{1:k},E_{1:k}\mid H_t,\operatorname{do}(B)\big).
$$

$Y$ includes behavior and human judgments, $C$ includes cost, $E$ records which evidence would actually be available. A decision needs their **joint** law. Conditioning on an observed action is different from intervening. Mark modeled interventions that lack randomized, mechanistic or other identifying evidence. Shared causes must be held fixed across imagined alternatives when comparing them. Real histories alone do not reveal all such couplings.

[Predictive representations of state](https://proceedings.neurips.cc/paper_files/paper/2001/hash/1e4d36177d71bbb3558e43af9577d70e-Abstract.html) motivate conditioning on future tests. The Forma design adds a separate exact projection $K(H_t)$ of authority, commitments and evidence identity. Two histories are interchangeable for a declared query family if they agree on the relevant $K$ and all $T$ in that family. A learned embedding $z=E_\theta(H,q,b)$ is an approximation to that quotient. Here $q$ is a question and $b$ is the compute budget. The definition permits different learned encodings for different questions. Every encoding must retain the path back to a recoverable source.

**Why continuation matters.** Include all prefixes of every admissible test. If two states have equal joint forecasts for each prefix and each continuation, conditioning on a positive-probability next observation yields equal forecasts afterward. This follows by dividing the joint probability of prefix and continuation by that of the prefix. An observation assigned zero probability requires re-opening the state. An approximate model can merge cases that a later question separates. Preserve exact memory to recover from that error.

**Why marginal accuracy is insufficient.** Suppose edits A and B each have a half chance of succeeding. If both succeed or fail together, trying B after A fails adds nothing. If only one succeeds in each possible world, B always works after A fails. Marginal scores and their calibration are identical. A rollout that samples a new hidden goal for each edit can recommend the wrong action. Test joint forecasts using explicitly linked alternatives with a common history. Retain non-identifiability when only one branch is ever observable.

## A finite, checkable bound on compression

Take the same legal set of policies on both sides, the same horizon and a bounded utility $0\le u\le L$. Assume that for **every** policy in the declared family, the full and compressed distributions over complete outcomes differ by at most $\epsilon$ in total variation. Then each policy's expected utility differs by at most $L\epsilon$. For a maximizing policy $\pi^*$ under the full view and $\hat\pi$ under the summary,

$$
V(\pi^*)-V(\hat\pi)
\le |V(\pi^*)-\hat V(\pi^*)|
+\hat V(\pi^*)-\hat V(\hat\pi)
+|\hat V(\hat\pi)-V(\hat\pi)|
\le 2L\epsilon.
$$

A gap larger than $2L\epsilon$ between the top two distinct values preserves the winner. If intervals overlap, recover details or abstain. A small average prediction loss does **not** give this uniform bound. An exact unknown obligation cannot be converted into a probability penalty. The result fails if compression changes the legal actions. This explains why identity, hard constraints and authority stay exact even if nearly all reasoning is approximate.

A useful new coordinate should separate states that had a costly collision. Train it on past experience. Freeze it. Evaluate decision loss on held-out histories for two purposes, with the old view, an equal-cost alternative, removed and shuffled coordinates, and the full information available to a grader reported separately. Reward decision utility after the costs of decoding, retaining, learning and fetching. A high-dimensional state with better reconstruction but no gain on decisions earns no promotion.

## Handling partial feedback without manufacturing certainty

Let $m_j$ record whether an outcome is observed, $\rho_j$ its sampling probability if known, and $\mu_j$ its provenance and support. With known positive sampling and conditional ignorability, $\mathbb E[m_j \ell_j/\rho_j\mid x]$ recovers the full expected loss for that item. If the probability is zero, the target cannot be learned from those records alone. When the evidence does not justify this weighting, report performance conditional on the observation policy. A historical CI log tells us about recorded test executions. It does not record every outcome of every unexecuted test. Maintain an unknown value when a witness is absent.

For a finite set of candidate worlds, a deterministic claim is supported only if all remaining admissible worlds satisfy it, its scope is complete and every required source is current. If a contrary world survives, test or ask for an observation that separates the **decision**. The expected value of a probe with response $y$ and cost $c$ is

$$
\mathbb E_y\max_{\pi\in\Pi(y)}V(\pi\mid y)
-\max_{\pi\in\Pi}V(\pi)-c.
$$

Include the option to abstain. An unanswered question is an outcome with a cost. A mandatory check is a prerequisite. It is outside this discretionary calculation. Two useless probes can become useful together, for instance when only their parity separates the hypotheses. [Chen, Hassani and Krause](https://proceedings.mlr.press/v54/chen17b.html) study decisions with correlated tests. Their guarantees do not automatically apply to unknown open-ended software worlds. Compare one-step, short-horizon and simple priority policies at matched observation budgets.

## An example of reuse without a handwritten conversion

In a real job let $s_{xt}$ be the forecast log odds of test class $t$ failing under change $x$ in a fixed historical state. Ordering tests by the risk predicted by $s$ is one use. Consider two possible changes A and B, and the information that one recorded failure occurred on the same test. Under conditionally independent Bernoulli outcomes,

$$
\Pr(Y_A=1\mid Y_A+Y_B=1,H)=
\frac{p_A(1-p_B)}{p_A(1-p_B)+p_B(1-p_A)}=\sigma(s_{At}-s_{Bt}).
$$

Even without independence the **ordering** is correct if the conditional marginal probabilities are correct in the common context. The joint term $\Pr(Y_A=Y_B=1)$ cancels from the difference between the two discordant probabilities. The logistic probability need not be correct. If the same test is unreliable on every change, a high general failure rate cannot explain which change is implicated. The [two-decision trial](ci/protocol.md) tests reuse of the same forecast with no change-specific answer rule. Correct inverse ranking still cannot identify a causal line of code.

## Taste and alignment

Distinguish a measurement, a latent judgment and a choice under constraints. A person's response can depend on the artifact $a$, actual brief $g$, project $d$, identity $u$, history $h$, presentation and noise. Give each axis $j$ its own score and uncertainty,

$$
s_j(a,g,d,u,h)= f_j(z_a,g) + p_j(z_a,d,h)+r_j(z_a,u,h)+i_j(z_a,g,d,u,h).
$$

The interaction term must allow preferences to change with the brief. Shrink unsupported personal terms toward a broader prior. A single observed vote cannot identify all these components. An anonymous dataset cannot test identity. Paired scores on two items identify only differences within a connected comparison graph. Swapping the presentation should reverse the preference prediction in the absence of order effects. Model genuine order bias explicitly when supported. Ties, incomparable alternatives, uncertainty and refusal are distinct observations.

Preserve factual status, feasible options, an independent recommendation and the human direction separately. Inspect disagreement, meaningful correction, an aesthetic departure and a later brief change. Test craft, fit, individual liking and durability on their own labels. The [DesignPref study](https://arxiv.org/abs/2511.20513) motivates evaluating individual disagreement. No aggregate agreement score proves an individual preference was understood.

## Verification has a source boundary

If two possible worlds produce identical observations under every available experiment but require different answers, every decision procedure driven by those observations has the same distribution in both worlds. It must fail in at least one world if forced to give a definite answer. Additional training can change a prior. It cannot turn indistinguishable histories into a proof. Request a trusted new source, change the question or remain unresolved. The [earlier recovery result](../intent/recovery/README.md) is exact only under an independent conjunction of bindings and adequate trustworthy judgments.

A verifier proves a proposition relative to a versioned set of assumptions. A real program run can falsify the particular contract it exercises. A finite sample is a proof only if the stated domain is finite and coverage is established. [The QuixBugs repair study](https://arxiv.org/abs/1805.03454) illustrates the gap between a plausible patch and a correct one. Keep generated alternatives, passing visible tests and independently checked outcomes in different fields.

## Training loop and identifiability

Train on one prefix with labels at later cuts. Preserve the same project owner, branch, goal, environment, capability and observation policy. Predict an outcome before it can enter training. Keep choices paired by context. Losses include outcome likelihood, ranking, calibration, binding, relative preference, cost and uncertainty where relevant. Report each component. Weighting them chooses where to spend optimization effort and can introduce interference. It never gives permission to break a hard condition. Compare shared and specialized parameters. Check tiny fits, gradients, subsampling, randomized labels, active-view removal, candidate coverage and cross-project transfer. Probe representation and optimizer failures independently.

The teacher only schedules or proposes training evidence. The student can learn a different representation. The judge cannot see reward selected by the student as independent ground truth. An isolated future cohort must grade transfer after all model choices have been frozen. A failed trial stays informative but becomes development evidence. Human authority, independence of witnesses and dataset provenance are external assumptions. Neither self-play nor a checksum supplies them.
