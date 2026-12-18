# Forma · A mathematical model of intent, judgment and initiative

13 December 2026 · Design proposal · [Failure audit](reassessment.md) · [Training and tests](training-design.md) · [Previous formulation](foundation.md)

**One shared representation, several distinct judgments.** A person reports that Copper used to be slow. The report is real. Current slowness is uncertain. The person has assigned no explicit performance task. Forma can develop its own reason to check for a regression. The four conclusions must coexist, even when they concern the same object.

## 1. What changes inside Forma?

At time t let h be the available history, including who said what, interface selection, observations, prior decisions, resources and current revision. Maintain a joint belief

$$
b_t(w,g,\theta,r)=P(w_t,g_t,\theta_t,r_t\mid h_t).
$$

Here w models software, hardware, people and possible consequences. The variable g represents interpreted human goals. The variable θ represents judgments by person and context. The variable r explains the communicative role of evidence, including reports, examples, questions and instructions. Several roles can apply simultaneously. Keep actual authority, verified evidence, commitments and Forma's own investigation proposals in separate versioned records. Never sample permission from this posterior.

A goal is a graph of linked predicates. Preserve the earlier hard conditions H, information requests Q and partial preference order P. Extend each condition with a source, affected party, bound variables and quantifiers, temporal interval, modality, guard, exceptions, dependencies and supersession links. A disjunction is one expression with alternatives. Two separate obligations require both. A correction targets a specific expression. Preserve unresolved references and the original evidence.

For example, “Test both editors. If either fails, report it before changing anything. Leave exports alone.” For editors E and task horizon T, one reading requires

$$
\bigwedge_{e\in E}\exists t\le T:\mathrm{test}(e,t),\quad
\forall e,t,u:\mathrm{fail}(e,t)\land \mathrm{write}(u)\land t<u
\Rightarrow\exists v\in(t,u):\mathrm{report}(e,v).
$$

The second formula alone lets Forma never report a failure if it never writes. If reporting is independently required add an eventual report by T for every failure. A ban on writes to export files and a ban on changing exported behavior also differ. Preserve those distinctions when consequential. A deadline still in the future can be pending. A witnessed forbidden write remains a violation after restoration. Check feasibility jointly before promising completion.

Internally use learned vectors for concepts, sparse relations for bindings, and retrievable witnesses for checks. A factor can join many conditions. Keep alternatives correlated. If the only equally likely goals are “change A, preserve B” and “preserve A, change B”, independent marginals give 25% mass to changing both and 25% to changing neither. Both interpretations are spurious. A compact representation can share the choice variable. Retain the full source when pruning proposals. No bounded search guarantees all relevant alternatives survived.

## 2. When learning is mathematically possible

A history distinction in the previous design describes what someone cares about. We also need to know whether **Forma can observe the distinction**. For a finite diagnostic, index candidate explanations by j, permitted probes by q and answers by y. Fix the response model and context. Define

$$
M_{(q,y),j}=P(y\mid q,j,h),\qquad p=M b .
$$

Here b is a distribution over candidates. Population response frequencies p are a thought experiment. One user's answer is a sample. If two columns coincide, no probe in this family distinguishes those explanations. With equal priors on that pair and identical distributions over entire accessible transcripts, every forced binary guess has error 1/2. With near overlap the minimum equal-prior error is $(1-\mathrm{TV}(P_1,P_2))/2$, obtained by choosing the larger likelihood at each transcript. Extra informative context can change the distributions.

**A more useful test than full recovery.** Let d list the losses of action A minus those of B under each explanation. If $d=M^\top u$, then $d^\top b=u^\top p$. The expected difference is determined even if b is ambiguous. Conversely, for a normalized response matrix and an unrestricted simplex, if d lies outside the row space, some null vector v has $d^\top v\ne0$. Column normalization implies the entries of v sum to zero. Perturb an interior b by sufficiently small ±εv. The two distributions give identical responses and different expected losses. Their preferred action may still be the same. Bound the minimum and maximum of $d^\top b$ over plausible b and see whether the sign can change. Hard constraints remain separate.

In the [Git contrast](goals/contrast.json), hold the body, reference and file fixed. Columns are shared, personal and personal-at-the-specified-time. Rows show whether a hypothetical record would count.

$$
M_{\rm yes}=\begin{pmatrix}
1&1&1\\
1&0&0\\
1&1&0
\end{pmatrix}
\quad
\begin{matrix}
\text{same author and time}\\
\text{other author, same time}\\
\text{same author, other time}
\end{matrix}
$$

The first row has rank one alone. The three together have determinant one. The second row alone separates shared from the rest, enough for that particular authorship decision. These are **judgments about records**. Looking up more actual records gives no new judgment. Near-dependent rows amplify measurement noise. With uncertain response models, vary both M and b and report sensitivity. The rank argument applies to the specified finite candidates. It gives no assurance that the true goal is among them.

This connects to [Armstrong and Mindermann on ambiguity in preference inference](https://arxiv.org/abs/1712.05812) and [cooperative inverse reinforcement learning](https://arxiv.org/abs/1606.03137). The matrix and decision test above are proposed for Forma.

## 3. Correctness under uncertain consequences

Model a policy π mapping histories available at each step to actions. Predict a distribution over trajectories under intervention, $P_w(\tau\mid h,\mathrm{do}(\pi))$. A historical co-edit estimates an association. Establish causal predictions with controlled changes, declared assumptions or a validated simulator. Preserve the difference between “worked once” and “will work across supported devices”. A lucky rollout cannot establish that a risky policy was acceptable.

For each factual claim store independent bits for scoped supporting and opposing evidence. Neither means unresolved, both means disputed. Include evidence dependencies so five copies of one log remain one source. A corrected goal can change the relevance of a trace without changing its facts.

For an irreversible commitment require live authority, adequate coverage of the relevant interpretation and environment, and satisfaction of every applicable hard condition across supported possibilities. For a complete policy over a declared bounded domain use

$$
\forall(w,g)\in K_t,\ \forall\tau\in\mathrm{Reach}_w(h,\pi): H_g(\tau)=1 .
$$

Require nonempty K and reachable histories. Check intermediate actions separately for permission, prefix safety and preservation of remaining obligations. Include explicit risk tolerances only where authorized. If coverage is missing, narrow the claim, collect evidence, or defer the affected action. A test suite establishes outcomes for its runs. A proof establishes a proposition under its assumptions. An omitted obligation can defeat either. Never interpret a small posterior as permission to discard a veto.

## 4. Taste and creative independence

Compare feasible alternatives x and y under a brief c, project, audience, person u and time. Keep measured outcomes, craft assessment, fit to brief, predicted human liking and Forma's own preference distinct. A strongly contrasting design can be an excellent response to a deliberate rebrand. An authorized choice changes the selected direction. It does not erase the earlier critique or establish a lifelong style.

Where criteria are ordered, keep a Pareto comparison. Dominance requires at least as good on every relevant criterion and better on one. When two designs trade clarity against originality, preserve the tradeoff. To predict an actual comparison, a proposed model uses

$$
s_{u,c}(x,y)=f_{u,c}(x)-f_{u,c}(y)+k_c(x,y)-k_c(y,x).
$$

With k zero this imposes a scalar ranking. The interaction can express cycles. Fit a separate response for tie, incomparable and unable to judge, then use a sigmoid of s conditional on a directional judgment. Keep model uncertainty separate from a respondent reporting uncertainty. Randomize display order and estimate position bias. Compare the interaction to the simpler baseline on repeated unseen pairs. Never sort a cycle as if it were a consistent total order.

A fundamental training problem is confounding. If each person only ever judges one project, an additive style effect $a_u+b_p$ is unchanged by adding δ to a person's effect and subtracting δ from their sole project's effect when that project is exclusive to them. Cross raters and projects, repeat designs under changed briefs and include technically strong unfamiliar styles. Estimate personal tendencies only where comparisons support them. Forma's own taste is a versioned recommendation learned from outcomes and critiques. Test independent reasons, sensitivity to new evidence and resistance to irrelevant pressure. No observed choice uniquely specifies a morally or aesthetically ideal preference. [Human comparison learning](https://arxiv.org/abs/1706.03741) motivates the feedback channel.

For creativity, let S contain at most k feasible candidates. Let z denote plausible needs or use conditions, and U a measured quality for that condition. A proposal for Chapter 5 is

$$
F(S)=\mathbb E_z[\max_{x\in S}U(x,z)]-\lambda\,\mathrm{cost}(S).
$$

Use a fallback candidate. For two equally likely briefs, scores (9,3) and (8,3) offer mean best quality 6. Replacing the second by (4,9) raises it to 9 at equal cost. This measures opportunity if the right candidate can be selected later. Also measure actual chosen quality and the gap to that ceiling. If no later evidence arrives, optimize the single decision using available information. Compare diversity in behavior, interaction and visual effect, penalize cosmetic duplicates, and use blind independent review. [MAP-Elites](https://arxiv.org/abs/1504.04909) offers a search baseline. Any learned definition of diversity must survive changes of surface style.

## 5. Forma's own intentions

An internally initiated goal records an observed discrepancy, hypothesized cause, affected people, stakes, available probes, expected result, allowed scope, resource ceiling, expiry and stopping condition. It can originate without a request. It can persist through restart, lose priority, or reactivate with new evidence. It cannot change a human instruction, grant itself access or silently become an implementation task.

Learn to propose concerns from discrepancies between predicted and observed consequences and from anticipated future failures. Estimate the **value of investigating** separately. Let R be minimal expected loss over permissible decisions, including waiting, warning and asking. For a permissible probe q that only reveals information,

$$
V(q)=R(b)-\sum_y P(y\mid b,q)R(b_{q,y})-C(q).
$$

For a probe that changes the world, compare full policies including its effects, delay and lost alternatives. Compare sequences when probes complement one another. For example, two independent fair bits determine a failure by XOR. Each bit alone leaves failure probability at 1/2. Knowing both removes all uncertainty. With unit wrong-decision loss and cost 0.1 per bit, either alone loses 0.1, the pair gains 0.3. A greedy scheduler misses this. Bound lookahead and record unexplored combinations.

**Worked example, illustrative units.** A regression has probability 0.10 and loss 100. A permitted mitigation eliminates it at cost 8. The best current loss is 8. A diagnostic has sensitivity 0.90 and false positive rate 0.10. A positive occurs with probability 0.18 and raises risk to 0.50. A negative leaves risk 0.01/0.82. Mitigate only after a positive. Expected remaining loss is 0.18 × 8 + 0.01 × 100 = 2.44. At cost 2 the probe gains **3.56**. If the same decision is mandatory regardless of the result, the immediate information benefit is zero. A useful warning can itself be a decision.

For longer-term curiosity estimate information about a reusable unknown Z by $I(Z;Y\mid h,q)=H(Y\mid h,q)-\mathbb E_Z H(Y\mid Z,h,q)$. Pure independent noise cancels. Reward this only within a bounded exploration allocation and validate improvement on later tasks. Avoid double counting when future benefit is already in R. Compare with [information gain exploration](https://arxiv.org/abs/1605.09674) and [curiosity under stochasticity](https://arxiv.org/abs/1808.04355).

Doubt should trigger a search for a disconfirming witness when decisions diverge. Frustration should trigger a strategy change after repeated low progress. Satisfaction should encourage stopping after supported completion. Each must earn its computational cost under ablation. Stop when evidence resolves the concern, authority expires, resources run out or no admissible investigation has sufficient expected benefit. Preserve unresolved status on a budget stop. These are hypotheses about functional drives. They make no claim about subjective experience.
