# A predictive state for changing intentions

13 December 2026 · Proposal for discussion · [Observed failures and exact experiments](README.md) · [Prior mathematics](../mathematics.md)

## 1. What should the representation remember?

The existing design already has uncertain goals, a world model, questions, preferences and a source ledger. The issue is **which distinctions must survive compression and how a teacher can tell whether they did**. A classifier can get the immediate decision right by losing a distinction that matters on the next turn.

Let \(h\) be the available history at a specific project revision. A test \(B\) specifies a protocol with one or more possible continuations. A continuation can change an input, vary an imagined outcome, reveal a fact, present alternatives together, or record a later correction. Define the learning target as a family of **joint** forecasts

$$
T_h(B,y)=\Pr(Y_B=y\mid h,\text{protocol }B).
$$

The protocol fixes the source, timing, what is shown together, what remains fixed and how a response is observed. A joint judgment can be obtained by showing one person several possible outcomes under one brief. Separate people judging different outcomes give different evidence. Unobserved alternative histories of the same person have no measured joint distribution merely because a simulator can draw them.

For the declared tests, two histories may share a predictive state exactly when their forecasts agree for every outcome of every continuation. Retain the source ledger and live permission checks even if forecasts coincide. A human-readable concept name is optional. Its representation has to preserve the consequences of changing it.

**Why include future turns?** For protocols closed under prefixing a step \(a\), an observed reply \(r\) with positive probability gives

$$
T_{har}(B,y)=
\frac{\Pr(r,y\mid h,a\text{ then }B)}
     {\Pr(r\mid h,a)}.
$$

Equal forecasts for every such test imply equal updated forecasts. Equality on today's answers alone has no such guarantee. This argument assumes compatible protocols with no anticipation of hidden future prompts. A surprising event assigned zero probability requires model revision. Never divide by zero. A finite sample of tests establishes only finite agreement.

This borrows the idea of predicting future observations under actions from [Littman, Sutton and Singh](https://papers.neurips.cc/paper/1983-predictive-representations-of-state.pdf) and context updates from [dynamic semantics](https://plato.stanford.edu/entries/dynamic-semantics/). Applying those ideas to linked software outcomes, corrections and evidence ownership is the Forma proposal.

## 2. What changes on a turn?

Use a learned distribution over possible updates to the existing graph. A single message can change several things. Preserve the identity of the event being discussed separately from its role in the conversation.

| Observed input | Possible state change | What still needs support |
|---|---|---|
| “I backed up Lotus yesterday.” | A report about an event with an actor, time, operation and target | Whether it happened and whether any task is assigned now |
| “Do the same for Aspen.” | Reuse a possible operation, bind Aspen and the new addressee | Which event was meant and authority to act |
| “Was a matching entry recorded?” | An issue about existence, potentially with an unsettled match condition | What counts, the evidence window and whether it is complete |
| “I haven't decided whether another account counts.” | A decision is pending with its owner | A later choice can establish a rule |
| “Use my account for this release only.” | A scoped rule may be created or revised | Scope, version and effects on earlier commitments |

A report can supply a referent without assigning anyone work. The previous [counterbalance exercise](../repair/counterbalance.py) scored references after reports conservatively as unresolved. Keep its historical grade. Test the competing reading with the originator before training a general rule.

For a fixed interpretation \(g\) and observed window \(W\), write \(N_g(W)\) for the number of matching records. Existence asks \(N_g>0\). Unique identification needs \(N_g=1\) and the identity. With two exact matches the first answer is yes and the second cannot select a single record. The [old ledger](../assurance/scope_ledger.py) already stores enough evidence for this distinction. Its downstream task asks for unique identification. Which question to answer remains a learned issue. [Partition semantics](https://plato.stanford.edu/entries/questions/#ParSem) gives a useful view of questions as distinctions among possible worlds.

Distinguish three origins of uncertainty.

1. **Unknown fact.** Inspect an authorized source or run a valid isolated experiment. A witnessed match can establish existence. Absence and uniqueness require sufficient coverage of the scoped domain.
2. **Existing criterion, unknown to Forma.** Retrieve an applicable decision or ask its owner about a case on which interpretations differ.
3. **Criterion yet to be chosen.** Preserve the open decision and its owner. Offer a reasoned recommendation if useful. A later choice changes the rule from that version onward. Recording it as a hidden fact about the past would corrupt memory.

These are possible effects, not phrase mappings. Keep uncertainty about which applies. A request to recommend a criterion can coexist with an unsettled user decision. Never turn a later preference, imagined action or prediction into authority.

## 3. An exact boundary for simple requests

Consider \(n\) independent Boolean effects. In this section alone a reading is a satisfiable conjunction with required set \(P\), forbidden set \(N\), and all other effects free. An abstract plan \(S\) fits when

$$
H_{P,N}(S)={\bf1}[P\subseteq S,\ N\cap S=\varnothing].
$$

### Checking a proposed reading

Let \(k=|P|+|N|\) and \(F\) be the remaining coordinates. Compare the candidate against a fixed, reliable judge from the same class.

1. The plans \(P\) and \(P\cup F\) must both fit. If \(F\) is empty they coincide.
2. For every \(i\in P\cup N\), the plan \(P\triangle\{i\}\) must fail. The triangle means toggling membership.

The two successes exclude every extra restriction on a free coordinate because each such coordinate occurs both ways. They also exclude a reversed sign on a fixed coordinate. Each failure proves the corresponding constraint is necessary, since only that bit changed. Thus agreement on at most \(k+2\) judgments proves equality **inside this class**. This is the classical teaching-set construction for conjunctions, adapted here to test a proposal. See [Goldman and Kearns](https://openscholarship.wustl.edu/cse_research/591/) and [the explicit monomial construction](https://www.sciencedirect.com/science/article/pii/S0304397508001448/pdf#page=5).

In the archive this used 1,467 abstract judgments for 420 consistent proposals. Simultaneously enabling all free effects can be unrealistic. Any collection of fitting examples showing both values of every free coordinate works in its place. A negative example must isolate the relevant condition. If feasibility prevents that, record a limit on identification.

### Recovering a rule after finding success

Given one accepted anchor \(S_*\), the exact signed rule follows from the set

$$
C=\{i:H(S_*\triangle\{i\})=0\},\qquad
P=S_*\cap C,\quad N=C\setminus S_*.
$$

Every binding condition rejects its one-bit violation, and toggling a free effect keeps the plan acceptable. For unrestricted conjunctions there are \(2^n\) rules compatible with a single accepted anchor, one for each possible fixed subset. Binary judgments require at least \(n\) further answers in the worst case to recover an unknown rule. **Verifying a proposed rule and discovering an unknown one have different costs.**

With a supplied perfect judge, the proposed positive plan or one of its 36 single changes yields an anchor on 418 of 420 consistent rows. Repeating the check around that anchor recovers those 418 signed labels. The second pass is outside the [probe budgets](plans.json). This is an upper bound on this specific exercise with ideal feedback. The previous reader still has 349 exact signed sets out of 432.

[Exhaustive check](plans.py) compares 59,049 ordered pairs of rules on five bits and checks recovery from every accepted anchor. The same script constructs a rule rejecting exactly \(x_0\land x_1\land\neg x_2\). The empty plan, all singletons and the full plan all pass. Four of 32 plans violate it. Both proposed checks can miss that interaction.

With arbitrary Boolean acceptance, any untested point can hide a disagreement. On a domain of \(2^n\) plans, a judge accepting everything and one rejecting just that point would be observationally identical on the tests. A learned prior can direct attention. It cannot certify completeness. Use verified project structure to restrict the domain where justified, retain uncertainty elsewhere and never require a human to grade a combinatorial search.

## 4. Why separate predictions can be perfect and still useless together

Hold content, file and reference fixed. Let \(a,t\) denote agreement on author and time. The five nondecreasing binary rules accepting the perfect match are \(1,a,at,t,a\lor t\). The old three are the first three. This is a deliberately bounded expansion for analysis.

| Hypothetical record | Any | Author | Both | Time | Either |
|---|---:|---:|---:|---:|---:|
| Neither agrees | 1 | 0 | 0 | 0 | 0 |
| Only time agrees | 1 | 0 | 0 | 1 | 1 |
| Only author agrees | 1 | 1 | 0 | 0 | 1 |
| Both agree | 1 | 1 | 1 | 1 | 1 |
| Exactly one qualifies among the two middle records | 0 | 1 | 0 | 1 | 0 |

For a probability distribution over rules, each row times that distribution predicts a yes frequency. The [seven original windows](../goals/contrast.json) give rank 3 for the old three and rank 3 for all five. They never hold the base fields fixed with both author and time different. Adding that singleton gives rank 4. The last row raises it to 5. This concerns separately observed frequencies. Linked answers to the first three rows already give five distinct patterns for a single fixed deterministic rule. See the [exact rational calculation](linked.py) and [tag cross-check](../assurance/ledger-results.json).

More generally, let \(p,q\) be the probabilities that each of two records qualifies, and let \(r\) be the probability both qualify under the same reading. Nonnegative probabilities for the four cells give

$$
\max(0,p+q-1)\le r\le\min(p,q),\qquad
|p-q|\le \Pr(\text{exactly one})=p+q-2r\le1-|p+q-1|.
$$

Every point in that interval is attainable by a joint law. With \(p=q=1/2\) the interval spans zero to one. The two mixtures in the [summary](README.md) attain its endpoints. The paired test says whether there is a unique match. It need not tell us **which** one.

Let \(\lambda\) mix the author-or-time-alone population with the both-or-either population. All individual response probabilities are constant in \(\lambda\), so any loss using only these marginal probabilities has exactly zero derivative along that direction. On the paired uniqueness question \(Y\), \(\Pr(Y=1)=\lambda\). With \(\lambda=\sigma(s)\), the binary log loss has derivative \(\lambda-Y\) with respect to \(s\). A linked answer creates a training signal that arbitrarily many unlinked repetitions of these same marginal measurements lack. Extra context, fixed-rule annotations or other observations can also identify the distinction.

Pairwise supervision has a limit too. Uniform distributions on even and odd parity of three acceptance bits agree on every single and pair distribution. The probability of exactly one success is respectively zero and \(3/4\). [Both distributions and a 289-point check of the bounds](linked.json) are included. This is a logical possibility, not a frequency estimate for human goals.

## 5. A candidate architecture to test

Keep [Chapter 1's versioned concepts and isolated branches](../../foundation/README.md), [Chapter 2's observations](../../perception/README.md) and [Chapter 3's scoped memories](../../memory/README.md). Replace the early choice of a single interpretation in the proposed learner. Keep the existing readers as controls.

**One internal state, many possible continuations.** Encode the history into shared concept vectors with event bindings and a distribution over latent interpretations \(z\). Reuse the same \(z\) for alternatives under one unchanged brief. On a correction, predict a transition \(p(z'\mid z,h,u)\) with explicit links to the claims being revised. Keep unaffected commitments and their evidence addressable. Let the input encoder learn which operation or visual property is shared. The 36 diagnostic slots, five receipt rules and hand-specified probes are excluded from the intended input representation.

**Separate consequence from acceptance.** A simulated change can predict a measured consequence, such as a file write, the loss of an unsaved draft, a compilation failure or a change of visual hierarchy. The acceptance model predicts how that consequence affects a specific brief. Source records distinguish simulated from observed outcomes. An observed file write can refute a claim of no writes. It cannot say whether the person cares about writes, visible changes, or both.

For example, consider “Keep the design, but make the page faster.” Compare two equally fast renderings. One preserves the original type hierarchy and the other changes it. Then compare two visually identical renderings with different latency. The first comparison tests design sensitivity and the second tests performance sensitivity. If both changes together harm readability on a small device, a third comparison matters. Record craft, fit, personal choice and Forma's recommendation separately. A person's override can change the selected design without erasing the evidence supporting a disagreement.

**Learn from linked judgments.** For a panel \(B\), draw a shared interpretation and forecast a vector of responses. A possible model and objective are

$$
p_\theta(y_B\mid h,B)=
\int p_\theta(z\mid h)\,p_\theta(y_B\mid z,h,B)\,dz,
\qquad
\mathcal L_B=-\log\sum_{y_B\in C_B}p_\theta(y_B\mid h,B).
$$

Here \(C_B\) contains all completions consistent with observed judgments under the stated protocol. Marginalize missing answers. A stated tie, refusal or pending decision is an observed response. For noisy sources include their response likelihood. Preserve dependence within a panel even if residual observations are conditionally independent given \(z\). Integrating a fresh \(z\) per item discards the linkage. If simultaneous presentation changes judgment, include order and grouping in \(B\) and validate separately on unprompted behavior. A shuffled panel is a control for dependence on formatting.

**Zoom in where the answer changes.** For a feasible outcome with binary judgment \(H\), changing an effect \(i\) gives a local difference \(H(S\triangle\{i\})-H(S)\). A jointly relevant pair can have both single differences zero and

$$
H(S\triangle\{i,j\})-H(S\triangle\{i\})-H(S\triangle\{j\})+H(S)\ne0 .
$$

Treat such a discrepancy as a reason to refine or add a shared factor. Only independently supported responses validate that factor. Apply this to candidate effects discovered in traces, including effects the first reading missed. Keep a cheap coarse forecast for unrelated concepts and reuse evidence only while all dependencies and scopes remain valid. Save any failing contrast as a regression with its exact source, revision and interpretation. The representation can learn a new latent dimension if it predicts held-out continuations better or compresses them at the same fidelity. A name or an attractive visualization proves neither.

**Choose the next observation by its effect on a decision.** For finite diagnostics let \(K\) be the live hypotheses and \(d(g)\) the decision under hypothesis \(g\). Count the still-disputed pairs \(D(K)=\sum_{i<j\in K}{\bf1}[d(i)\ne d(j)]\). For a permitted, positive-cost test \(b\) with supported replies \(y\), one conservative priority is

$$
\frac{D(K)-\max_{y:K_{b,y}\ne\emptyset}D(K_{b,y})}{\mathrm{cost}(b)} ,
\quad
K_{b,y}=\{g\in K:g\text{ allows reply }y\}.
$$

This favors a cheap test that resolves relevant disagreement even under an unfavorable reply. Count each distinct hypothesis once. Duplicated or omitted candidates distort this score. With noisy replies use the [earlier expected value calculation](../mathematics.md) for scheduling. A tie or zero gain cannot certify correctness. If every imagined outcome is rejected, seek an accepted example, an overlooked effect or a mistaken assumption. If no hypothesis survives evidence, reopen the representation. A newly made decision is a transition, so do not eliminate earlier states by retroactively enforcing it.

## 6. How to falsify the proposal

Use the [existing 64-prefix design](../training-design.md) before training. Cover four software and four visual situations, each crossing requested work, observed evidence and permission. Within each situation include linked outcomes, a correction and a hidden interaction. Collect the originator's judgments independently of model proposals wherever possible. Two independent readers should identify evidence and disagreement. A fabricated teacher is suitable for testing the algebra only.

| Stage | Required comparison | Stop condition |
|---|---|---|
| Expressibility | Trace the update and the predictions by hand for every prefix and eight identical-prefix pairs | Any necessary distinction is inexpressible, a hidden distinction is asserted before the reveal, or a correction silently alters an unrelated condition |
| Evidence | Identify a source that could distinguish each consequential pair, or mark the decision as open | A claimed resolution depends on an unavailable judgment, impossible outcome, or permission inferred from desirability |
| Learning, only after both checks | Same inputs, feedback budget and encoder. Compare the old direct readout, independent outcome prediction and the joint learner. Break episode links as a control | No reproducible advantage on fresh joint decisions and later corrections, or equally good results after destroying the claimed information |
| Transfer | Hold out people, projects, wording families and combinations together. Include unseen operations, plausible wrong evidence and rejected plans. Freeze before scoring | Any false commitment, lost prohibition, unreported ambiguity, or accuracy gain bought by refusing all useful answers |

Measure joint log loss, first-plan success, signed-set errors, false and lost restrictions, correct answers at matched abstention, recovery after revision and checks per decision separately. Grade the proposal of a useful alternative **before** showing the judge's reply. Grade the ability to predict that reply **before** revealing it. Test the final choice on an unseen continuation. The same model supplying and grading its own imagined reply earns no evidence.

The next decision concerns this representation and the source of judgments. Training at scale, automatic action, subjective experience and a Chapter 5 handoff remain outside this result. The [existing chapter gates](../contract.md) still govern advancement.
